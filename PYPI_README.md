TaskMajor — MCP workflows for AI agents

Summary
TaskMajor connects your AI assistants to TaskWarrior, enabling programmatic task management. Lightweight and extensible, TaskMajor exposes an MCP server that agents can query to create, list, and modify tasks using standardized requests.

Key features
- Native access to the TaskWarrior engine without requiring a separate TaskWarrior binary
- Profile system to adapt TaskMajor behavior to workflows (GTD, project management, sprints)
- Simple HTTP/JSON and stdio entrypoints for easy integration with agents and tooling
- Intended for local or private deployments where agents need direct, scriptable task control

Installation

pip install taskmajor

Quick start

Start the server:

    taskmajor

By default the server listens on http://localhost:8888. To run with a specific profile:

    taskmajor --profile productivity

Basic usage
- Point your agent to the MCP endpoint (HTTP/JSON, WebSocket or stdio when supported).
- Use an MCP-compatible client or send simple HTTP requests to the /mcp endpoint.

Example: simple handshake (HTTP)

    curl -sS -X POST http://localhost:8888/mcp/handshake \
      -H 'Content-Type: application/json' \
      -d '{"client":"example","version":"1.0"}'

Expected minimal response:

    { "status": "ok", "mcp_version": "1.0" }

Configuration notes
- Configure profiles to enable or restrict features and define views or task filters.
- Command-line flags and environment variables are available; see package docs for full options.

Security
- Do not expose the MCP endpoint to the public Internet without strong authentication and network controls.
- Use bearer tokens and bind the server to localhost or a private network during development.

Contributing
- Contributions and integration guides are welcome. Provide copy-paste snippets and tested examples in PRs.

License

MIT

(Short, focused README intended for PyPI packaging. For full documentation, consult the project repository.)