"""Lab 5.6 · A spend cap the loop cannot cross.

A loop drafts replies to all 12 Kestrel tickets, but it has a budget. Before each call it works out the
WORST case: the counted input tokens plus max_tokens of output. If that could take the run over the
cap, the loop stops before it sends. Checking after the call is too late: the money is already spent.

Run from this folder with the labs environment active:
    python budget_guard.py                  # cap US$0.0008: the loop stops part-way
    python budget_guard.py --cap 0.002      # a looser cap: every ticket fits
"""
import json
import sys
from pathlib import Path

import anthropic
from dotenv import load_dotenv

load_dotenv()                    # copies ANTHROPIC_API_KEY from labs/.env into the environment
client = anthropic.Anthropic()   # reads ANTHROPIC_API_KEY by itself
MODEL = "claude-haiku-5-5"       # every lab uses Claude Haiku 5.5
IN, OUT = 0.10, 0.50             # US$ per million tokens on Haiku 5.5
MAX_TOKENS = 1024                # the per-call ceiling on output, thinking included

CAP = float(sys.argv[sys.argv.index("--cap") + 1]) if "--cap" in sys.argv else 0.0008
tickets = [json.loads(line) for line in Path("../../data/tickets.jsonl").read_text().splitlines()]
system = "You draft replies for the Kestrel Outfitters support desk. Three sentences at most."

spent = 0.0
done = 0
print(f"Budget cap: US${CAP:.4f} for the run, max_tokens {MAX_TOKENS} per call\n")
print(f"{'Ticket':7}{'Worst case':>12}{'Spent before':>14}{'Actual':>10}  Decision")
for t in tickets:
    messages = [{"role": "user", "content": t["body"]}]
    tokens_in = client.messages.count_tokens(model=MODEL, system=system, messages=messages).input_tokens  # free
    worst = tokens_in * IN / 1e6 + MAX_TOKENS * OUT / 1e6
    if spent + worst > CAP:
        print(f"{t['id']:7}{worst:>12.6f}{spent:>14.6f}{'-':>10}  STOP: this call could take the run over the cap")
        break
    r = client.messages.create(model=MODEL, max_tokens=MAX_TOKENS, output_config={"effort": "low"},
                               system=system, messages=messages)
    actual = r.usage.input_tokens * IN / 1e6 + r.usage.output_tokens * OUT / 1e6
    print(f"{t['id']:7}{worst:>12.6f}{spent:>14.6f}{actual:>10.6f}  sent ({r.stop_reason})")
    spent += actual
    done += 1

print(f"\nDrafted {done} of {len(tickets)} tickets for US${spent:.6f}. The cap was never crossed.")
print("The outer guard: a monthly spend limit on the Console workspace that owns the key.")
