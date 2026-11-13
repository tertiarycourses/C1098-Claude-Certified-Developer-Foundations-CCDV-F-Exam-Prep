"""Lab 1.3 · One tool call, by hand: tool_use out, tool_result back.

Call 1: Claude sees the get_order tool and answers with stop_reason "tool_use".
Your code runs get_order on ../../data/orders.json.
Call 2: you send the history plus a tool_result, and Claude writes the final answer.

Run from this folder with the labs environment active:
    python tool_call.py
    python tool_call.py --question "What did I pay for order K-5003?"
"""
import argparse
import json
from pathlib import Path

import anthropic
from dotenv import load_dotenv

load_dotenv()
client = anthropic.Anthropic()
MODEL = "claude-haiku-5-5"
ORDERS = {o["id"]: o for o in json.loads((Path(__file__).resolve().parents[2] / "data" / "orders.json").read_text())}

SYSTEM = "You answer for the Kestrel Outfitters support desk. Use the tools to look things up; never guess order details."
TOOLS = [{
    "name": "get_order",
    "description": "Look up one Kestrel order by its id (for example K-5003). Returns the item, amount, status and delivery date. "
                   "Use it whenever the customer mentions an order id.",
    "input_schema": {"type": "object",
                     "properties": {"order_id": {"type": "string", "description": "The order id, such as K-5003"}},
                     "required": ["order_id"]},
}]


def get_order(order_id):
    """The real tool: plain Python, run by your code, never by Claude."""
    order = ORDERS.get(order_id)
    return json.dumps(order) if order else f"No order {order_id}. Ask the customer to check the id."


parser = argparse.ArgumentParser()
parser.add_argument("--question", default="Has my order K-5004 been delivered yet?")
args = parser.parse_args()
messages = [{"role": "user", "content": args.question}]
cost = 0.0

# Call 1: Claude decides whether it needs the tool.
r1 = client.messages.create(model=MODEL, max_tokens=1024, system=SYSTEM, tools=TOOLS, messages=messages)
cost += r1.usage.input_tokens * 0.10 / 1e6 + r1.usage.output_tokens * 0.50 / 1e6
print("Call 1 stop_reason:", r1.stop_reason)

if r1.stop_reason == "tool_use":
    messages.append({"role": "assistant", "content": r1.content})   # keep Claude's tool_use turn in the history
    results = []
    for block in r1.content:
        if block.type == "tool_use":
            print(f"  Claude asks for: {block.name}({block.input})  id={block.id}")
            output = get_order(**block.input)
            print(f"  Your code returns: {output}")
            results.append({"type": "tool_result", "tool_use_id": block.id, "content": output})
    messages.append({"role": "user", "content": results})            # every result, in ONE user message

    # Call 2: Claude reads the result and answers.
    r2 = client.messages.create(model=MODEL, max_tokens=1024, system=SYSTEM, tools=TOOLS, messages=messages)
    cost += r2.usage.input_tokens * 0.10 / 1e6 + r2.usage.output_tokens * 0.50 / 1e6
    print("Call 2 stop_reason:", r2.stop_reason)
    print("Answer:", "".join(b.text for b in r2.content if b.type == "text"))
else:
    print("Answer (no tool needed):", "".join(b.text for b in r1.content if b.type == "text"))

print(f"Cost: about US${cost:.6f} at $0.10 / $0.50 per million tokens")
