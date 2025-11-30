import asyncio
import os
from services.mcp_service import MCPService

async def test_mcp():
    print("Testing MCP connection...")
    service = MCPService()
    
    try:
        # Load from config
        import json
        config_path = os.path.join(os.path.dirname(__file__), "config", "mcp_servers.json")
        with open(config_path, "r") as f:
            config = json.load(f)
            
        for server in config.get("servers", []):
            if server.get("type") == "sse":
                await service.connect_sse(
                    server["name"],
                    server["url"],
                    server.get("headers")
                )
            else:
                await service.connect_stdio(
                    server["name"],
                    server["command"],
                    server["args"],
                    server.get("env")
                )
        
        print("Connected to servers. Fetching tools...")
        # Wait for tools to be populated
        for _ in range(10):
            tools = await service.get_all_tools()
            if tools:
                break
            await asyncio.sleep(1)
            
        print(f"Found {len(tools)} tools:")
        for t in tools:
            print(f"- {t['name']}")
            
    except Exception as e:
        import traceback
        traceback.print_exc()
        print(f"Error: {e}")
    finally:
        await service.cleanup()

if __name__ == "__main__":
    asyncio.run(test_mcp())
