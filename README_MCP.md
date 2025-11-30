# MCP Integration for Aethera Assist

Aethera Assist now supports the **Model Context Protocol (MCP)**, allowing it to connect to external tools like Google Calendar, Gmail, and more.

## How it Works

1.  **MCP Servers**: You run "MCP Servers" that expose tools (like "add_calendar_event" or "read_email").
2.  **Aethera Backend**: Connects to these servers via standard input/output (stdio).
3.  **Agents**: The AI agents (Collector, Planner, Motivation) can now see and use these tools to help you.

## Configuration

To add new tools, edit the `backend/config/mcp_servers.json` file.

### Example: Google Calendar

To use the Google Calendar MCP server (requires Node.js):

1.  Ensure you have `npx` installed.
2.  Edit `backend/config/mcp_servers.json`:

```json
{
  "servers": [
    {
      "name": "gcal",
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-google-calendar"],
      "env": {}
    }
  ]
}
```

3.  Restart the backend server (`start-server.bat`).
4.  The first time you run it, the Google Calendar server might ask for authentication in the terminal window.

## Supported Servers

You can use any MCP-compliant server. Check out the [MCP Registry](https://github.com/modelcontextprotocol/servers) for more.

-   **Google Drive**: `@modelcontextprotocol/server-google-drive`
-   **Slack**: `@modelcontextprotocol/server-slack`
-   **Postgres**: `@modelcontextprotocol/server-postgres`
-   **Filesystem**: `@modelcontextprotocol/server-filesystem`

## Troubleshooting

-   **Connection Failed**: Check the backend console logs. Ensure the command exists and is executable.
-   **Authentication**: Some servers (like Google) require OAuth. They usually print a URL to the console for you to visit.
