"""Lab 8.3 · A plain MCP client: start server.py, then use each primitive. No Claude involved.

Run from this folder with the labs environment active:
    python client.py
"""
import asyncio
import json
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

# The client starts the server as a subprocess, with the same Python (so the mcp package is there).
SERVER = StdioServerParameters(command=sys.executable, args=["server.py"])


def show(result):
    """Print a tool result: its text content and whether the server flagged it as an error."""
    text = " ".join(" ".join(getattr(c, "text", "").split()) for c in result.content)
    print(f"   is_error={result.is_error}  ->  {text[:160]}")


async def main():
    async with stdio_client(SERVER) as (read, write):
        async with ClientSession(read, write) as session:
            info = await session.initialize()                       # 1. the handshake
            print("1. Connected to server:", info.server_info.name)

            tools = (await session.list_tools()).tools              # 2. discovery
            print("2. Tools    :", [t.name for t in tools])
            for t in tools:
                print(f"   - {t.name}: {t.description.splitlines()[0]}")
                print(f"     input schema: {json.dumps(t.input_schema.get('properties', {}))}")
            print("   Resources:", [str(r.uri) for r in (await session.list_resources()).resources])
            print("   Prompts  :", [p.name for p in (await session.list_prompts()).prompts])

            print("3. Call check_stock('TENT-2P')")                  # 3. tool calls
            show(await session.call_tool("check_stock", {"sku": "TENT-2P"}))
            print("   Call lookup_order('K-5003')")
            show(await session.call_tool("lookup_order", {"order_id": "K-5003"}))
            print("   Call check_stock('TENT-3P'): a SKU that doesn't exist")
            bad = await session.call_tool("check_stock", {"sku": "TENT-3P"})
            show(bad)

            res = await session.read_resource("kestrel://policy")   # 4. resource
            print("4. Resource kestrel://policy, first line:", res.contents[0].text.splitlines()[0])

            p = await session.get_prompt("refund_reply", {"order_id": "K-5003"})   # 5. prompt
            print("5. Prompt refund_reply(K-5003):", p.messages[0].content.text[:110], "...")

            print("\nChecks")
            print(" ", "PASS" if len(tools) == 3 else "FAIL", "three tools discovered")
            print(" ", "PASS" if bad.is_error else "FAIL", "an unknown SKU comes back as isError, with a next step")


asyncio.run(main())
