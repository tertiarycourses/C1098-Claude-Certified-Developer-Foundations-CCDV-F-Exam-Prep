"""Lab 8.4 · Your Lab 8.3 MCP server, used by Claude through the Claude Agent SDK.

Run from this folder with the labs environment active:
    python agent_with_mcp.py
    python agent_with_mcp.py "Is the TENT-3P in stock?"      # ask your own question
"""
import asyncio
import sys
from pathlib import Path

from claude_agent_sdk import (AssistantMessage, ClaudeAgentOptions, ResultMessage, TextBlock,
                              ToolResultBlock, ToolUseBlock, UserMessage, query)
from dotenv import load_dotenv

load_dotenv()                        # ANTHROPIC_API_KEY from labs/.env
MODEL = "claude-haiku-5-5"           # every lab uses Claude Haiku 5.5
SERVER = Path(__file__).resolve().parent.parent / "lab-3-build-an-mcp-server" / "server.py"
QUESTION = sys.argv[1] if len(sys.argv) > 1 else (
    "A customer asks: is the 2-person tent in stock in Singapore, and what is the status of my order K-5003?")

options = ClaudeAgentOptions(
    model=MODEL,
    # The SDK starts your server as a subprocess and speaks MCP to it over stdio.
    mcp_servers={"kestrel": {"type": "stdio", "command": sys.executable, "args": [str(SERVER)]}},
    tools=[],                                             # no built-in tools: only the MCP server's
    allowed_tools=["mcp__kestrel__list_products", "mcp__kestrel__check_stock", "mcp__kestrel__lookup_order"],
    setting_sources=[],                                   # ignore any CLAUDE.md or settings on this machine
    system_prompt="You answer for the Kestrel Outfitters support desk. Use the kestrel tools for facts. Be brief.",
    max_turns=6,
)


async def main():
    calls, errors, cost = [], 0, 0.0
    print("Question:", QUESTION, "\n")
    async for m in query(prompt=QUESTION, options=options):
        if isinstance(m, AssistantMessage):
            for b in m.content:
                if isinstance(b, ToolUseBlock):              # tool names are mcp__<server>__<tool>
                    calls.append(b.name)
                    print(f"TOOL CALL   {b.name} {b.input}")
                elif isinstance(b, TextBlock):
                    print("CLAUDE     ", b.text)
        elif isinstance(m, UserMessage) and isinstance(m.content, list):
            for b in m.content:
                if isinstance(b, ToolResultBlock):
                    text = b.content if isinstance(b.content, str) else " ".join(c.get("text", "") for c in b.content or [])
                    errors += bool(b.is_error)
                    print(f"TOOL RESULT {'(is_error) ' if b.is_error else ''}{' '.join(str(text).split())[:150]}")
        elif isinstance(m, ResultMessage):
            cost = m.total_cost_usd or 0.0
            print(f"\nDone: {m.subtype}, {m.num_turns} turns, about US${cost:.4f}")

    print("\nChecks")
    print(" ", "PASS" if any(c.startswith("mcp__kestrel__") for c in calls) else "FAIL", "Claude called your MCP server's tools:", sorted(set(calls)))


asyncio.run(main())
