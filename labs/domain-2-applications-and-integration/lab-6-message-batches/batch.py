"""Lab 2.6 · Half price: tag all 12 tickets with the Message Batches API.

Every request carries a custom_id (the ticket id). Results come back in ANY order,
so they are matched to tickets by custom_id, never by position.

Run from this folder with the labs environment active:
    python batch.py                     # submit, then wait up to 10 minutes
    python batch.py --wait 60           # wait at most 60 seconds, then stop
    python batch.py --check <batch_id>  # fetch the results of a batch later (also: --check last)
"""
import argparse
import json
import time
from pathlib import Path

import anthropic
from dotenv import load_dotenv

load_dotenv()
client = anthropic.Anthropic()
MODEL = "claude-haiku-5-5"
LABELS = ["refund", "delivery", "shipping", "exchange", "cancellation", "product_question", "account", "other"]
OUT = Path("out")
OUT.mkdir(exist_ok=True)

tickets = {t["id"]: t for t in map(json.loads, Path("../../data/tickets.jsonl").read_text().splitlines())}


def submit():
    requests = [{
        "custom_id": t["id"],                         # the only link from a result back to its ticket
        "params": {
            "model": MODEL,
            "max_tokens": 1024,
            "output_config": {"effort": "low", "format": {"type": "json_schema", "schema": {
                "type": "object", "properties": {"label": {"type": "string", "enum": LABELS}},
                "required": ["label"], "additionalProperties": False}}},
            "system": "You label Kestrel Outfitters support tickets. Pick the single best label.",
            "messages": [{"role": "user", "content": f"Subject: {t['subject']}\n\n{t['body']}"}],
        },
    } for t in tickets.values()]
    batch = client.messages.batches.create(requests=requests)
    (OUT / "last_batch.txt").write_text(batch.id)
    print(f"Submitted batch {batch.id} with {len(requests)} requests (saved to out/last_batch.txt).")
    return batch.id


def wait(batch_id, limit):
    start = time.time()
    while True:
        b = client.messages.batches.retrieve(batch_id)
        c = b.request_counts
        print(f"  {time.time() - start:5.0f} s  status={b.processing_status}  processing={c.processing}  succeeded={c.succeeded}  errored={c.errored}")
        if b.processing_status == "ended":
            return True
        if time.time() - start > limit:
            print(f"\nStill running after {limit} s. Nothing is lost: fetch it later with\n  python batch.py --check {batch_id}")
            return False
        time.sleep(10)


def results(batch_id):
    tags, arrival, tok_in, tok_out = {}, [], 0, 0
    for res in client.messages.batches.results(batch_id):
        arrival.append(res.custom_id)
        if res.result.type == "succeeded":
            msg = res.result.message
            tags[res.custom_id] = json.loads("".join(b.text for b in msg.content if b.type == "text"))["label"]
            tok_in += msg.usage.input_tokens
            tok_out += msg.usage.output_tokens
        else:                                          # errored, canceled or expired: resubmit only these
            tags[res.custom_id] = f"<{res.result.type}: resubmit>"
    print("\nOrder the results arrived in:", ", ".join(arrival))
    print("Order the tickets were sent:  ", ", ".join(tickets))
    print("\nMatched by custom_id:")
    for tid, t in tickets.items():
        print(f"  {tid}  {tags.get(tid, '<missing>'):17} {t['subject']}")
    full = tok_in * 0.10 / 1e6 + tok_out * 0.50 / 1e6
    print(f"\nTokens {tok_in} in / {tok_out} out. Realtime price about US${full:.6f}; batch price (50% off) about US${full / 2:.6f}.")
    print("Takeaway: batches cost half and finish within 24 hours, in any order. Use them when nobody is waiting.")


ap = argparse.ArgumentParser()
ap.add_argument("--wait", type=int, default=600, help="seconds to wait for the batch (default 600)")
ap.add_argument("--check", metavar="BATCH_ID", help="fetch results for an existing batch id, or 'last'")
args = ap.parse_args()

if args.check:
    batch_id = (OUT / "last_batch.txt").read_text().strip() if args.check == "last" else args.check
    if wait(batch_id, 0):
        results(batch_id)
else:
    batch_id = submit()
    if wait(batch_id, args.wait):
        results(batch_id)
