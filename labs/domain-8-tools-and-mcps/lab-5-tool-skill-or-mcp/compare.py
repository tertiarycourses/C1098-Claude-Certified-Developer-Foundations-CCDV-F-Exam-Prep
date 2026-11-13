"""Lab 8.5 · One question, two ways: Claude Code's built-in tools versus a custom tool (Claude Agent SDK).

Run from this folder with the labs environment active:
    python compare.py
    python compare.py "Which orders are still in transit?"     # ask your own question
"""
import asyncio
import json
import sys
from pathlib import Path

from claude_agent_sdk import (AssistantMessage, ClaudeAgentOptions, ResultMessage, TextBlock, ToolUseBlock,
                              create_sdk_mcp_server, query, tool)
from dotenv import load_dotenv

load_dotenv()                        # ANTHROPIC_API_KEY from labs/.env
MODEL = "claude-haiku-5-5"           # every lab uses Claude Haiku 5.5
DATA = Path(__file__).resolve().parent.parent.parent / "data"       # labs/data
ORDERS = {o["id"]: o for o in json.loads((DATA / "orders.json").read_text())}
QUESTION = sys.argv[1] if len(sys.argv) > 1 else "What is the item, amount and status of order K-5005? One sentence."
SYSTEM = "You answer for the Kestrel Outfitters support desk. Be brief."


# Way 2: a custom tool. It runs in this Python process, exposed to Claude through an in-process SDK MCP server.
@tool("get_order", "Get one Kestrel order by id (format K-5001): item, amount in SGD, status, delivery date.",
      {"order_id": str})
async def get_order(args):
    order = ORDERS.get(args["order_id"])
    if order is None:
        return {"content": [{"type": "text", "text": f"No order {args['order_id']}. Ids run K-5001 to K-5008."}], "is_error": True}
    return {"content": [{"type": "text", "text": json.dumps(order)}]}


WAYS = {
    # Way 1: built-in tools. Claude reads and searches the files in labs/data itself. No code from you.
    "Built-in tools (Read, Grep)": ClaudeAgentOptions(
        model=MODEL, cwd=str(DATA), tools=["Read", "Grep", "Glob"], allowed_tools=["Read", "Grep", "Glob"],
        setting_sources=[], system_prompt=SYSTEM + " The shop's data files are in the current folder.", max_turns=8),
    "Custom tool (get_order)": ClaudeAgentOptions(
        model=MODEL, tools=[], mcp_servers={"kestrel": create_sdk_mcp_server("kestrel", tools=[get_order])},
        allowed_tools=["mcp__kestrel__get_order"], setting_sources=[], system_prompt=SYSTEM, max_turns=8),
}


async def run(name, options):
    calls, answer, result = [], "", None
    async for m in query(prompt=QUESTION, options=options):
        if isinstance(m, AssistantMessage):
            for b in m.content:
                if isinstance(b, ToolUseBlock):
                    calls.append(f"{b.name}({', '.join(f'{k}={v}' for k, v in b.input.items())})")
                elif isinstance(b, TextBlock):
                    answer = b.text
        elif isinstance(m, ResultMessage):
            result = m
    print(f"== {name}")
    for c in calls:
        print("   tool call:", c[:110])
    print("   answer   :", " ".join(answer.split()))
    usage = result.usage or {}
    tokens = usage.get("input_tokens", 0) + usage.get("cache_read_input_tokens", 0) + usage.get("cache_creation_input_tokens", 0)
    print(f"   {len(calls)} tool calls, {result.num_turns} turns, {tokens} input tokens, about US${result.total_cost_usd or 0:.4f}\n")
    return len(calls)


async def main():
    print("Question:", QUESTION, "\n")
    counts = [await run(name, options) for name, options in WAYS.items()]
    print("Checks")
    if len(sys.argv) == 1:
        print(" ", "PASS" if all(counts) else "FAIL", "both ways answered the order question by calling a tool")
    else:
        print(f"  Tool calls: built-in {counts[0]}, custom {counts[1]}. A custom tool only does what you built it to do.")
    print("  Built-in tools: no code to write, but Claude searches the raw files and sees whatever matches,")
    print("  including other tickets' text. Custom tool: a few lines of code, and Claude gets only the one order, in fewer tokens.")


asyncio.run(main())
