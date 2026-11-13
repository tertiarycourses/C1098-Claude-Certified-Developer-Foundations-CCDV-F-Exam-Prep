"""Lab 1.2 · A workflow: route the ticket, then draft the reply.

Step 1 (one cheap call): classify each ticket into a fixed label.
Gate (code): reject any label outside the fixed set.
Step 2 (code decides the path): known labels get a fixed reply path; only "investigate" goes on to a drafting call.

Run from this folder with the labs environment active:
    python route_and_draft.py              # all 12 Kestrel tickets
    python route_and_draft.py --ticket T-206
"""
import argparse
import json
from pathlib import Path

import anthropic
from dotenv import load_dotenv

load_dotenv()
client = anthropic.Anthropic()
MODEL = "claude-haiku-5-5"
DATA = Path(__file__).resolve().parents[2] / "data"

LABELS = ["order_status", "shipping_time", "refund_or_replacement", "cancel_order", "product_question", "investigate"]

# The fixed paths. Code, not the model, decides what happens for each label.
PATHS = {
    "order_status": "Template: look up the order and send its status.",
    "shipping_time": "Template: send the shipping-times page for the customer's country.",
    "refund_or_replacement": "Fixed steps: confirm identity, check the 30-day window, refund up to SGD 200 or escalate.",
    "cancel_order": "Fixed steps: cancel if in transit, otherwise start a return.",
    "product_question": "Template: link the product page and care guide.",
    "investigate": "Open-ended: draft a reply with Claude for a person to review.",
}

calls = tokens_in = tokens_out = 0


def ask(system, user, effort):
    """One Messages API call. Returns the text and counts tokens for the cost line."""
    global calls, tokens_in, tokens_out
    r = client.messages.create(model=MODEL, max_tokens=1024, system=system,
                               output_config={"effort": effort},
                               messages=[{"role": "user", "content": user}])
    calls += 1
    tokens_in += r.usage.input_tokens
    tokens_out += r.usage.output_tokens
    return "".join(b.text for b in r.content if b.type == "text").strip()


def classify(ticket):
    system = ("You classify Kestrel Outfitters support tickets. Reply with exactly one label from this list and nothing else: "
              + ", ".join(LABELS) + ". Use investigate only when the next step depends on facts nobody has checked yet.")
    return ask(system, f"Subject: {ticket['subject']}\n\n{ticket['body']}", effort="low")


def draft(ticket):
    system = "You draft short, polite replies for the Kestrel Outfitters support desk. Three sentences at most. A person reviews before sending."
    return ask(system, f"Subject: {ticket['subject']}\n\n{ticket['body']}", effort="medium")


parser = argparse.ArgumentParser()
parser.add_argument("--ticket", help="run one ticket, e.g. T-206")
args = parser.parse_args()

tickets = [json.loads(line) for line in (DATA / "tickets.jsonl").read_text().splitlines() if line.strip()]
if args.ticket:
    tickets = [t for t in tickets if t["id"] == args.ticket]

for t in tickets:
    label = classify(t)
    # The gate between the steps: a label outside the fixed set never reaches the next step.
    if label not in LABELS:
        print(f"{t['id']}  GATE REJECTED label {label!r}: sent to a person")
        continue
    print(f"{t['id']}  {label:<22} -> {PATHS[label]}")
    if label == "investigate":
        print("        draft:", draft(t))

cost = tokens_in * 0.10 / 1e6 + tokens_out * 0.50 / 1e6
print(f"\n{len(tickets)} tickets · {calls} calls · {tokens_in} tokens in / {tokens_out} out · about US${cost:.5f}")
