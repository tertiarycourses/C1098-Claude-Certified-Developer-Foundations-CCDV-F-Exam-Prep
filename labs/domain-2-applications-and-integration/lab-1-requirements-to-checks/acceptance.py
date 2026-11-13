"""Lab 2.1 · Turn each requirement into a check you can run.

The support head's brief, written as numbers, then checked on real calls:
  R1  Every ticket gets one label from the allowed list.
  R2  The answer is valid JSON our code can read.
  R3  A ticket is labelled within 8 seconds.
  R4  Labelling costs under US$0.001 per ticket.

Run from this folder with the labs environment active:
    python acceptance.py
"""
import json
import time
from pathlib import Path

import anthropic
from dotenv import load_dotenv

load_dotenv()
client = anthropic.Anthropic()
MODEL = "claude-haiku-5-5"

LABELS = ["refund", "delivery", "shipping", "exchange", "cancellation", "product_question", "account", "other"]
MAX_SECONDS = 8.0          # R3
MAX_COST_USD = 0.001       # R4
PRICE_IN, PRICE_OUT = 0.10 / 1e6, 0.50 / 1e6   # Haiku 5.5, US$ per token

SCHEMA = {
    "type": "object",
    "properties": {"label": {"type": "string", "enum": LABELS}, "reason": {"type": "string"}},
    "required": ["label", "reason"],
    "additionalProperties": False,
}

tickets = [json.loads(line) for line in Path("../../data/tickets.jsonl").read_text().splitlines()][:6]
failures = 0
print(f"{'Ticket':7} {'Label':17} {'R1':4} {'R2':4} {'R3 secs':9} {'R4 US$':10}")
for t in tickets:
    start = time.perf_counter()
    r = client.messages.create(
        model=MODEL,
        max_tokens=1024,
        output_config={"effort": "low", "format": {"type": "json_schema", "schema": SCHEMA}},
        system="You label Kestrel Outfitters support tickets. Pick the single best label.",
        messages=[{"role": "user", "content": f"Subject: {t['subject']}\n\n{t['body']}"}],
    )
    secs = time.perf_counter() - start
    cost = r.usage.input_tokens * PRICE_IN + r.usage.output_tokens * PRICE_OUT
    text = "".join(b.text for b in r.content if b.type == "text")
    try:
        label = json.loads(text)["label"]
        r2 = True
    except (json.JSONDecodeError, KeyError):
        label, r2 = "?", False
    r1 = label in LABELS
    r3 = secs <= MAX_SECONDS
    r4 = cost <= MAX_COST_USD
    ok = lambda b: "PASS" if b else "FAIL"
    failures += not (r1 and r2 and r3 and r4)
    print(f"{t['id']:7} {label:17} {ok(r1):4} {ok(r2):4} {secs:5.2f} {ok(r3):4} {cost:.6f} {ok(r4)}")

print()
print("Acceptance:", "ALL REQUIREMENTS MET" if failures == 0 else f"{failures} ticket(s) failed a requirement")
print("Takeaway: a requirement you can't check isn't a requirement yet. Put a number on it, then test it on real calls.")
