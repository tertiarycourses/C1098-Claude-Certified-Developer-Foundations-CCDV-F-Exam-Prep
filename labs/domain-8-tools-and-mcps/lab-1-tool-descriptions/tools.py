"""Lab 8.1 · Same two tools, same prompt: only the descriptions change. Which tool does Claude pick?

Run from this folder with the labs environment active:
    python tools.py            # clear descriptions: what, when to use, when not to, input format
    python tools.py --vague    # one-line descriptions: "Look up records." / "Search data."
"""
import sys

import anthropic
from dotenv import load_dotenv

load_dotenv()                    # ANTHROPIC_API_KEY from labs/.env
client = anthropic.Anthropic()
MODEL = "claude-haiku-5-5"       # every lab uses Claude Haiku 5.5
VAGUE = "--vague" in sys.argv

# The tool NAMES stay the same in both runs, so only the descriptions can make the difference.
CLEAR = {
    "kestrel_lookup": "Get ONE ORDER by its order id, format K-5001. Returns the item, amount in SGD, status "
                      "(delivered or in_transit) and delivery date. Use it whenever the message names an order or asks "
                      "about a delivery, refund or cancellation of an order. Do not use it for customer accounts.",
    "kestrel_search": "Find a CUSTOMER ACCOUNT by customer id (format C-1001), name or email. Returns tier, country "
                      "and the date they joined. Use it for questions about a person's account, membership tier or "
                      "contact details. It does not return orders: use kestrel_lookup for those.",
}
VAGUE_TEXT = {"kestrel_lookup": "Look up records.", "kestrel_search": "Search data."}
INPUT = {"type": "object", "properties": {"query": {"type": "string", "description": "What to look up"}}, "required": ["query"]}
TOOLS = [{"name": n, "description": (VAGUE_TEXT if VAGUE else CLEAR)[n], "input_schema": INPUT} for n in CLEAR]

# Four customer messages and the tool a support engineer would expect for each.
CASES = [
    ("Has order K-5004 shipped yet?", "kestrel_lookup"),
    ("What membership tier is Mei Ling Tan on?", "kestrel_search"),
    ("I want to return the tent I bought, order K-5003. Was it delivered?", "kestrel_lookup"),
    ("Which country is customer C-1003 based in?", "kestrel_search"),
]

print("Descriptions:", "VAGUE" if VAGUE else "CLEAR")
for t in TOOLS:
    print(f"  {t['name']}: {t['description'][:90]}{'...' if len(t['description']) > 90 else ''}")
print()

right, cost = 0, 0.0
for message, expected in CASES:
    r = client.messages.create(
        model=MODEL, max_tokens=1024, tools=TOOLS,
        system="You are the Kestrel Outfitters support assistant. Use a tool to get facts before answering.",
        messages=[{"role": "user", "content": message}],
    )
    cost += r.usage.input_tokens * 0.10 / 1e6 + r.usage.output_tokens * 0.50 / 1e6
    picked = next((b.name for b in r.content if b.type == "tool_use"), "no tool")   # the first tool Claude asked for
    ok = picked == expected
    right += ok
    print(f"{'PASS' if ok else 'MISS'}  {message:<68} -> {picked:<15} (expected {expected})")

print(f"\nCorrect picks: {right} of {len(CASES)} with {'vague' if VAGUE else 'clear'} descriptions · about US${cost:.4f}")
print("Claude chooses a tool mainly from its name and description, so the description is where you fix a wrong pick.")
