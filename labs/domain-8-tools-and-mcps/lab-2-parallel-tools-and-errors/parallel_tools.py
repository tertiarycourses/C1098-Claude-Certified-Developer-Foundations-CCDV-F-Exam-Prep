"""Lab 8.2 · Parallel tool calls, all results in ONE message, and an error Claude can act on.

Run from this folder with the labs environment active:
    python parallel_tools.py
    python parallel_tools.py --crash     # the tempting design: a bad id raises an exception and the loop dies
"""
import json
import sys
from pathlib import Path

import anthropic
from dotenv import load_dotenv

load_dotenv()                    # ANTHROPIC_API_KEY from labs/.env
client = anthropic.Anthropic()
MODEL = "claude-haiku-5-5"       # every lab uses Claude Haiku 5.5
CRASH = "--crash" in sys.argv

DATA = Path(__file__).resolve().parent.parent.parent / "data"
ORDERS = {o["id"]: o for o in json.loads((DATA / "orders.json").read_text())}

TOOLS = [{
    "name": "get_order",
    "description": "Get one Kestrel order by its id (format K-5001): item, amount in SGD, status and delivery date. "
                   "Call it once per order id. If several orders are asked about, request them all at once.",
    "input_schema": {"type": "object", "properties": {"order_id": {"type": "string"}}, "required": ["order_id"]},
}]


def get_order(order_id):
    """Run the tool. Returns (content, is_error)."""
    if order_id in ORDERS:
        return json.dumps(ORDERS[order_id]), False
    if CRASH:
        return ORDERS[order_id], False                      # KeyError: the whole program stops here
    # An error Claude can act on: what went wrong, and what to do next.
    return (f"No order '{order_id}'. Kestrel order ids run from K-5001 to K-5008. "
            "Ask the customer to check the id on their receipt; don't guess another id."), True


question = "Please check my orders K-5001, K-5004 and K-5099 and tell me where each one is."
messages = [{"role": "user", "content": question}]
print("Customer:", question, "\n")

cost, turn, first_turn_calls, errors_sent = 0.0, 0, 0, 0
while True:
    turn += 1
    r = client.messages.create(model=MODEL, max_tokens=2048, tools=TOOLS, messages=messages,
                               system="You are the Kestrel Outfitters support assistant. Use tools for facts. Be brief.")
    cost += r.usage.input_tokens * 0.10 / 1e6 + r.usage.output_tokens * 0.50 / 1e6
    calls = [b for b in r.content if b.type == "tool_use"]
    print(f"Turn {turn}: stop_reason={r.stop_reason}, tool_use blocks in this ONE response: {len(calls)}")
    if turn == 1:
        first_turn_calls = len(calls)
    messages.append({"role": "assistant", "content": r.content})       # keep Claude's turn, tool_use blocks included
    if r.stop_reason != "tool_use":
        print("\nClaude:", "".join(b.text for b in r.content if b.type == "text"))
        break

    results = []
    for c in calls:                                                     # run every requested call...
        content, is_error = get_order(c.input["order_id"])
        errors_sent += is_error
        print(f"   get_order({c.input['order_id']}) -> {'is_error: ' if is_error else ''}{content[:90]}")
        results.append({"type": "tool_result", "tool_use_id": c.id, "content": content, "is_error": is_error})
    messages.append({"role": "user", "content": results})              # ...and send ALL results in ONE user message
    print(f"   sent {len(results)} tool_result blocks back in one user message\n")
    if turn >= 5:                                                       # a runaway guard, not the stop condition
        break

print(f"\nAbout US${cost:.4f}")
print("Checks")
print(" ", "PASS" if first_turn_calls > 1 else "NOTE", f"Claude asked for {first_turn_calls} tool calls in one turn (parallel tool use)")
print(" ", "PASS" if errors_sent else "FAIL", "the unknown id went back as is_error with a next step, and the loop kept going")
