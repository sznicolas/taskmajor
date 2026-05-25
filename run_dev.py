#!/usr/bin/env python
"""
DEV script to launch TaskMajor in stdio mode (ideal for testing with Hermes / CLI)
"""
import asyncio
import sys
from taskmajor.bootstrap.core import create_mcp

async def main():
    # Passing the profile via cli_profile (the actual parameter)
    mcp, _, _ = create_mcp(cli_profile="productivity")
    
    print("🚀 TaskMajor MCP started in stdio mode (dev)", file=sys.stderr)
    print("   Profile: productivity", file=sys.stderr)
    print("   Waiting for JSON-RPC requests...", file=sys.stderr)
    
    await mcp.run_async(transport="stdio")

if __name__ == "__main__":
    asyncio.run(main())
