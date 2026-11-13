"""Lab 6.1 · Give Claude the order record, not a guess.

Asks the same customer question twice: once with no context, once with the customer's
order record and the support policy in context. Run from this folder with the labs environment active:
    python with_context.py
"""
import json
from pathlib import Path

import anthropic
from dotenv import load_dotenv

load_dotenv()                    # copies ANTHROPIC_API_KEY from labs/.env into the environment
client = anthropic.Anthropic()
MODEL = "claude-haiku-5-5"       # every lab uses Claude Haiku 5.5
DATA = Path(__file__).resolve().parents[2] / "data"

QUESTION = "Hi, this is Arjun (customer C-1002). Can I still get a refund for my tent? It leaks."
SYSTEM = "You answer for the Kestrel Outfitters support desk. Reply in two or three sentences. Today is 2026-11-13."


def text_of(response):
    return "".join(block.text for block in response.content if block.type == "text")


def ask(system, label):
    response = client.messages.create(model=MODEL, max_tokens=1024, system=system,
                                      messages=[{"role": "user", "content": QUESTION}])
    print(f"--- {label} ---")
    print(text_of(response))
    print(f"(tokens: {response.usage.input_tokens} in / {response.usage.output_tokens} out)\n")
    return response


# 1. No context: Claude has never seen Kestrel's orders or policy, so it can only guess or ask.
r1 = ask(SYSTEM, "Without context")

# 2. With context: the code looks up the facts and puts them in the prompt, inside tags.
orders = [o for o in json.loads((DATA / "orders.json").read_text()) if o["customer"] == "C-1002"]
policy = (DATA / "policy.md").read_text()
context = (f"{SYSTEM}\n\n<policy>\n{policy}</policy>\n\n"
           f"<orders customer=\"C-1002\">\n{json.dumps(orders, indent=1)}\n</orders>\n\n"
           "Answer only from the policy and the orders above. If they don't settle it, say what is missing.")
r2 = ask(context, "With the order record and the policy")

answer = text_of(r2)
print("Check: the answer names the tent's order or amount :", "PASS" if ("K-5003" in answer or "649" in answer) else "CHECK BY EYE")
print("Check: the answer mentions the SGD 200 supervisor rule:", "PASS" if ("supervisor" in answer.lower() or "200" in answer) else "CHECK BY EYE")

usage = [r1.usage, r2.usage]
cost = sum(u.input_tokens * 0.10 / 1e6 + u.output_tokens * 0.50 / 1e6 for u in usage)
print(f"\nCost        : about US${cost:.6f} for both calls at $0.10 / $0.50 per million tokens")
