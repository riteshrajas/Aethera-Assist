"""
MCP Client Service - Connects to MCP servers via Streamable HTTP
Replaces the old SSE-based approach with production-ready HTTP transport
"""

import asyncio
from typing import List, Dict, Any, Optional
from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client
import logging
import httpx

logger = logging.getLogger(__name__)


class MCPClientService:
    """Client for connecting to multiple MCP servers via HTTP"""
    
    def __init__(self):
        self.sessions: Dict[str, ClientSession] = {}
        self.servers: Dict[str, str] = {}  # name -> url mapping
        self.tools: List[Dict[str, Any]] = []
        self.resources: List[Dict[str, Any]] = []
        self.connected_servers: set = set()
    
    def register_server(self, name: str, url: str):
        """Register an MCP server URL"""
        self.servers[name] = url
        logger.info(f"Registered MCP server: {name} -> {url}")
    
    async def _check_server_health(self, url: str, timeout: float = 2.0) -> bool:
        """Check if server is reachable"""
        try:
            async with httpx.AsyncClient(timeout=timeout) as client:
                response = await client.get(url, follow_redirects=False)
                return response.status_code < 500
        except Exception as e:
            logger.debug(f"Server health check failed for {url}: {e}")
            return False
    
    async def connect(self, name: str):
        """Connect to a registered MCP server"""
        if name not in self.servers:
            raise ValueError(f"Server {name} not registered")
        
        url = self.servers[name]
        logger.info(f"[*] Connecting to MCP server ({name}): {url}")
        
        try:
            # First check if server is reachable
            is_healthy = await self._check_server_health(url)
            if not is_healthy:
                raise ConnectionError(f"Server {name} at {url} is not responding")
            
            # Connect via streamable HTTP with timeout
            try:
                async with asyncio.timeout(5):
                    async with streamablehttp_client(url) as (read_stream, write_stream, _):
                        # Create client session
                        session = ClientSession(read_stream, write_stream)
                        await session.initialize()
                        
                        self.sessions[name] = session
                        self.connected_servers.add(name)
                        
                        # Fetch and register tools
                        tools_result = await session.list_tools()
                        for tool in tools_result.tools:
                            self.tools.append({
                                "name": tool.name,
                                "description": tool.description,
                                "input_schema": tool.inputSchema,
                                "server": name,
                            })
                        
                        # Fetch and register resources (optional)
                        try:
                            resources_result = await session.list_resources()
                            for resource in resources_result.resources:
                                self.resources.append({
                                    "uri": str(resource.uri),
                                    "name": resource.name,
                                    "description": resource.description,
                                    "server": name,
                                })
                        except Exception as e:
                            logger.warning(f"Could not fetch resources from {name}: {e}")
                        
                        logger.info(f"[+] Connected to {name}. Found {len(tools_result.tools)} tools")
            except asyncio.TimeoutError:
                raise ConnectionError(f"Timeout connecting to {name} at {url}")
            
        except Exception as e:
            logger.error(f"[-] Failed to connect to MCP server {name}: {e}")
            # Don't re-raise - allow graceful degradation
    
    async def connect_all(self):
        """Connect to all registered servers with timeout"""
        tasks = []
        for name in self.servers:
            tasks.append(self._safe_connect(name))
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        connected_count = sum(1 for r in results if r is True)
        logger.info(f"Connected to {connected_count}/{len(self.servers)} MCP servers")
    
    async def _safe_connect(self, name: str):
        """Safely connect to a server without crashing"""
        try:
            await asyncio.wait_for(self.connect(name), timeout=5.0)
            return True
        except asyncio.TimeoutError:
            logger.warning(f"Timeout connecting to {name}")
            return False
        except Exception as e:
            logger.warning(f"Could not connect to {name}: {e}")
            return False
    
    async def call_tool(
        self,
        server_name: str,
        tool_name: str,
        arguments: Dict[str, Any],
    ) -> Any:
        """Call a tool on a specific server"""
        if server_name not in self.sessions:
            raise ValueError(f"Server {server_name} not connected. Available: {list(self.connected_servers)}")
        
        session = self.sessions[server_name]
        logger.info(f"[>] Calling tool: {server_name}/{tool_name}")
        
        try:
            result = await asyncio.wait_for(
                session.call_tool(tool_name, arguments),
                timeout=10.0
            )
            return result
        except asyncio.TimeoutError:
            logger.error(f"[-] Tool call timeout: {server_name}/{tool_name}")
            raise
        except Exception as e:
            logger.error(f"[-] Tool call failed: {e}")
            raise
    
    async def read_resource(self, server_name: str, uri: str) -> str:
        """Read a resource from a server"""
        if server_name not in self.sessions:
            raise ValueError(f"Server {server_name} not connected")
        
        session = self.sessions[server_name]
        
        try:
            result = await session.read_resource(uri)
            # Extract text from result
            if result.contents and len(result.contents) > 0:
                content = result.contents[0]
                if hasattr(content, 'text'):
                    return content.text
                return str(content)
            return ""
        except Exception as e:
            logger.error(f"❌ Failed to read resource {uri}: {e}")
            raise
    
    async def get_all_tools(self) -> List[Dict[str, Any]]:
        """Get all available tools from all connected servers"""
        return self.tools
    
    async def get_all_resources(self) -> List[Dict[str, Any]]:
        """Get all available resources from all connected servers"""
        return self.resources
    
    async def cleanup(self):
        """Close all connections"""
        for name, session in self.sessions.items():
            try:
                # The session context manager should handle cleanup
                logger.info(f"Closing session with {name}")
            except Exception as e:
                logger.warning(f"Error closing session with {name}: {e}")
        
        self.sessions.clear()


# Singleton instance
_mcp_service: Optional[MCPClientService] = None


def get_mcp_service() -> MCPClientService:
    """Get the global MCP service instance"""
    global _mcp_service
    if _mcp_service is None:
        _mcp_service = MCPClientService()
    return _mcp_service


async def initialize_mcp_service(servers: Optional[Dict[str, str]] = None) -> MCPClientService:
    """Initialize and connect to MCP servers"""
    service = get_mcp_service()
    
    # Default servers if not provided
    if servers is None:
        servers = {
            "tasks": "http://127.0.0.1:8001/mcp",
            "schedule": "http://127.0.0.1:8002/mcp",
        }
    
    # Register servers
    for name, url in servers.items():
        service.register_server(name, url)
    
    # Connect to all servers with graceful timeout
    try:
        await asyncio.wait_for(service.connect_all(), timeout=10.0)
    except asyncio.TimeoutError:
        logger.warning("MCP service connection timed out - continuing without MCP servers")
    except Exception as e:
        logger.warning(f"MCP service initialization failed: {e} - continuing without MCP servers")
    
    return service
