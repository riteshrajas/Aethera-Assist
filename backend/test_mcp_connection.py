"""
Test MCP Server Connections
Tests connectivity to both task and schedule MCP servers
"""

import asyncio
import json
import os
from services.mcp_client_service import MCPClientService


async def test_mcp_connection():
    """Test connection to MCP servers and list available tools"""
    print("=" * 60)
    print("Testing MCP Server Connections")
    print("=" * 60)
    
    # Initialize service
    service = MCPClientService()
    
    # Load server configuration
    config_path = os.path.join(os.path.dirname(__file__), "config", "mcp_servers.json")
    
    try:
        with open(config_path, "r") as f:
            config = json.load(f)
    except FileNotFoundError:
        print(f"❌ Config file not found: {config_path}")
        return
    except json.JSONDecodeError as e:
        print(f"❌ Invalid JSON in config file: {e}")
        return
    
    servers = config.get("servers", [])
    
    if not servers:
        print("⚠️  No servers configured in mcp_servers.json")
        return
    
    print(f"\n📋 Found {len(servers)} server(s) in configuration:\n")
    
    # Register servers
    for server in servers:
        name = server.get("name")
        url = server.get("url")
        description = server.get("description", "")
        
        print(f"  • {name}: {url}")
        print(f"    {description}")
        
        service.register_server(name, url)
    
    print("\n" + "=" * 60)
    print("Connecting to servers...")
    print("=" * 60 + "\n")
    
    # Connect to all servers
    await service.connect_all()
    
    # Check connection status
    if not service.connected_servers:
        print("❌ Failed to connect to any MCP servers")
        print("\n💡 Make sure the servers are running:")
        print("   Terminal 1: python mcp_servers/task_server.py")
        print("   Terminal 2: python mcp_servers/schedule_server.py")
        return
    
    print(f"✅ Connected to {len(service.connected_servers)} server(s):")
    for server_name in service.connected_servers:
        print(f"   • {server_name}")
    
    # Get all tools
    print("\n" + "=" * 60)
    print("Available Tools")
    print("=" * 60 + "\n")
    
    tools = await service.get_all_tools()
    
    if not tools:
        print("⚠️  No tools found")
    else:
        print(f"Found {len(tools)} tool(s):\n")
        
        # Group by server
        by_server = {}
        for tool in tools:
            server = tool.get("server", "unknown")
            if server not in by_server:
                by_server[server] = []
            by_server[server].append(tool)
        
        for server_name, server_tools in by_server.items():
            print(f"📦 {server_name.upper()} ({len(server_tools)} tools):")
            for tool in server_tools:
                print(f"   • {tool['name']}")
                print(f"     {tool.get('description', 'No description')}")
            print()
    
    # Get all resources
    print("=" * 60)
    print("Available Resources")
    print("=" * 60 + "\n")
    
    resources = await service.get_all_resources()
    
    if not resources:
        print("⚠️  No resources found")
    else:
        print(f"Found {len(resources)} resource(s):\n")
        
        for resource in resources:
            print(f"   • {resource.get('uri')}")
            print(f"     {resource.get('description', 'No description')}")
            print(f"     Server: {resource.get('server')}")
        print()
    
    # Test a simple tool call
    print("=" * 60)
    print("Testing Tool Call")
    print("=" * 60 + "\n")
    
    if "tasks" in service.connected_servers:
        try:
            print("Calling: tasks/list_tasks")
            result = await service.call_tool("tasks", "list_tasks", {})
            print(f"✅ Success! Got {result.get('total', 0)} tasks")
            print(f"   Active tasks: {result.get('active_count', 0)}")
        except Exception as e:
            print(f"❌ Tool call failed: {e}")
    
    print("\n" + "=" * 60)
    print("Test Complete!")
    print("=" * 60)
    
    # Cleanup
    await service.cleanup()


if __name__ == "__main__":
    try:
        asyncio.run(test_mcp_connection())
    except KeyboardInterrupt:
        print("\n\n⚠️  Test interrupted by user")
    except Exception as e:
        print(f"\n\n❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
