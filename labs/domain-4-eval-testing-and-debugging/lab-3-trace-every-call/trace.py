"""Lab 4.3 · Log every call to a trace file, then find the bad one.

A small Kestrel pipeline runs three steps per ticket: classify, draft a reply, write a one-line summary.
Every call goes through traced_call(), which appends one JSON line to out/trace.jsonl: the step, request id,
model, outcome, stop_reason, tokens, latency and cost. Two settings in CONFIG are wrong on purpose.
The second half of the script reads the trace back and points at the calls that went wrong.

Run from this folder with the labs environment active:
    python trace.py
"""
import json
import time
from pathlib import Path

import anthropic
from dotenv import load_dotenv

load_dotenv()                    # copies ANTHROPIC_API_KEY from labs/.env into the environment
client = anthropic.Anthropic()   # reads ANTHROPIC_API_KEY by itself
MODEL = "claude-haiku-5-5"       # every lab uses Claude Haiku 5.5

# Two bugs hide in this config, the way they would in a real deploy. The trace will find them.
CONFIG = {
    "classify": {"model": MODEL, "max_tokens": 1024},
    "draft":    {"model": MODEL, "max_tokens": 120},          # too small for a reply: some drafts get cut off
    "summary":  {"model": "claude-haiku-5.5", "max_tokens": 1024},   # dot instead of dash: not a model id
}
TRACE = Path("out/trace.jsonl")
TRACE.parent.mkdir(exist_ok=True)
TRACE.write_text("")             # a fresh trace for each run


def traced_call(step, ticket_id, prompt):
    """Call Claude with the step's config and log one JSON line, whether the call works or not."""
    cfg = CONFIG[step]
    row = {"step": step, "ticket": ticket_id, "model": cfg["model"], "max_tokens": cfg["max_tokens"]}
    start = time.perf_counter()
    text = ""
    try:
        r = client.messages.create(model=cfg["model"], max_tokens=cfg["max_tokens"],
                                   thinking={"type": "disabled"},
                                   messages=[{"role": "user", "content": prompt}])
        text = "".join(b.text for b in r.content if b.type == "text")
        row |= {"outcome": "ok", "request_id": r._request_id, "stop_reason": r.stop_reason,
                "tokens_in": r.usage.input_tokens, "tokens_out": r.usage.output_tokens,
                "cost_usd": round(r.usage.input_tokens * 0.10 / 1e6 + r.usage.output_tokens * 0.50 / 1e6, 7)}
    except anthropic.APIStatusError as err:
        row |= {"outcome": f"{type(err).__name__} {err.status_code}", "request_id": err.request_id,
                "stop_reason": None, "tokens_in": 0, "tokens_out": 0, "cost_usd": 0.0}
    row["latency_ms"] = round((time.perf_counter() - start) * 1000)
    with TRACE.open("a") as f:
        f.write(json.dumps(row) + "\n")
    return text


# ------------------------------------------------------------------ run the pipeline
tickets = [json.loads(line) for line in Path("../../data/tickets.jsonl").read_text().splitlines()]
for t in [x for x in tickets if x["id"] in ("T-201", "T-206", "T-208")]:
    label = traced_call("classify", t["id"], "Label this support ticket with one word from: refund, replacement, "
                        f"shipping, cancel, other. Reply with the word only.\n\n{t['body']}")
    traced_call("draft", t["id"], f"Write a friendly, complete reply (about 120 words) to this ticket, labelled {label}:\n\n{t['body']}")
    traced_call("summary", t["id"], f"Summarise this ticket in one line:\n\n{t['body']}")
print(f"Pipeline done: {len(TRACE.read_text().splitlines())} calls logged to {TRACE}\n")

# ------------------------------------------------------------------ read the trace back
rows = [json.loads(line) for line in TRACE.read_text().splitlines()]
print(f"{'Step':9}{'Ticket':7}{'Outcome':22}{'stop_reason':13}{'In':>5}{'Out':>5}{'ms':>7}  Request id")
for r in rows:
    print(f"{r['step']:9}{r['ticket']:7}{r['outcome']:22}{str(r['stop_reason']):13}{r['tokens_in']:>5}{r['tokens_out']:>5}"
          f"{r['latency_ms']:>7}  {r['request_id']}")

failed = [r for r in rows if r["outcome"] != "ok"]
cut = [r for r in rows if r["stop_reason"] == "max_tokens"]
print("\nWhat the trace says")
for r in failed[:1]:
    print(f"- {len(failed)} calls failed, all in step '{r['step']}': {r['outcome']} for model '{r['model']}'."
          " Same error every time: a config fault, not the model. Retrying won't help.")
if cut:
    print(f"- {len(cut)} calls returned HTTP 200 but stopped on max_tokens, all in step '{cut[0]['step']}'"
          f" (max_tokens {cut[0]['max_tokens']}). Those replies are cut off mid-sentence.")
slow = max(rows, key=lambda r: r["latency_ms"])
print(f"- Slowest call: {slow['step']} on {slow['ticket']}, {slow['latency_ms']} ms.")
print(f"- Total cost: about US${sum(r['cost_usd'] for r in rows):.6f}")
