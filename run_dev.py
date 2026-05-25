#!/usr/bin/env python
"""
DEV script to launch TaskMajor in stdio mode
"""

import asyncio
import sys

from taskmajor.bootstrap.core import create_mcp

# ←←← Crée l'objet au niveau module (obligatoire pour mcp run)
mcp, _, _ = create_mcp(cli_profile="productivity")

print("🚀 TaskMajor MCP started in stdio mode (dev)", file=sys.stderr)
print("   Profile: productivity", file=sys.stderr)
print("   Waiting for JSON-RPC requests...", file=sys.stderr)

if __name__ == "__main__":
    asyncio.run(mcp.run_async(transport="stdio"))
