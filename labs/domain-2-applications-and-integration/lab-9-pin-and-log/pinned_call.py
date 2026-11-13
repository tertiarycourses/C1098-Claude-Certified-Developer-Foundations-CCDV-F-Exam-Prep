"""Lab 2.9 · Pin the model, version the prompt, log the request id.

The model id and the prompt version come from reviewed config (config.toml), never from the shell.
The prompt file is checked against its recorded SHA-256 before any call, and every call is logged.

Run from this folder with the labs environment active:
    python pinned_call.py           # triage two tickets, append each call to out/calls.jsonl
    python pinned_call.py --hash    # print the prompt file's current SHA-256 (for a reviewed release)
"""
import argparse
import hashlib
import json
import os
import sys
import time
import tomllib                      # Python 3.11+ (the labs environment uses 3.12)
from pathlib import Path

import anthropic
from dotenv import load_dotenv

load_dotenv()
client = anthropic.Anthropic()

cfg = tomllib.loads(Path("config.toml").read_text())
MODEL = cfg["model"]["id"]                                   # claude-haiku-5-5, from reviewed config
prompt_path = Path(cfg["prompt"]["file"])
prompt = prompt_path.read_text()
actual_hash = hashlib.sha256(prompt.encode()).hexdigest()

ap = argparse.ArgumentParser()
ap.add_argument("--hash", action="store_true", help="print the prompt file's SHA-256 and stop")
if ap.parse_args().hash:
    print(actual_hash)
    sys.exit(0)

for var in ("MODEL", "CLAUDE_MODEL", "ANTHROPIC_MODEL"):
    if os.environ.get(var):
        print(f"Ignored {var}={os.environ[var]}: the model comes from config.toml, not the shell.")

if actual_hash != cfg["prompt"]["sha256"]:
    print(f"BLOCKED: {prompt_path} was edited in place.")
    print(f"  recorded sha256 {cfg['prompt']['sha256'][:16]}...  actual {actual_hash[:16]}...")
    print("  Save the change as a new version (a new file and a new version number), review it, then update config.toml.")
    sys.exit(1)
print(f"Model {MODEL} · prompt {cfg['prompt']['version']} · sha256 {actual_hash[:16]}... verified\n")

tickets = {t["id"]: t for t in map(json.loads, Path("../../data/tickets.jsonl").read_text().splitlines())}
Path("out").mkdir(exist_ok=True)
used = {"in": 0, "out": 0}
for tid in ("T-206", "T-208", "T-207"):
    t = tickets[tid]
    r = client.messages.create(model=MODEL, max_tokens=1024, output_config={"effort": "low"}, system=prompt,
                               messages=[{"role": "user", "content": f"{t['subject']}\n{t['body']}"}])
    priority = "".join(b.text for b in r.content if b.type == "text").strip().lower()
    used["in"] += r.usage.input_tokens
    used["out"] += r.usage.output_tokens
    record = {
        "time": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "ticket": tid,
        "model_requested": MODEL,
        "model_served": r.model,                     # what actually answered
        "prompt_version": cfg["prompt"]["version"],
        "prompt_sha256": actual_hash,
        "request_id": r._request_id,                 # quote this to Anthropic support
        "stop_reason": r.stop_reason,
        "usage": {"in": r.usage.input_tokens, "out": r.usage.output_tokens},
        "priority": priority,
    }
    with open("out/calls.jsonl", "a") as f:
        f.write(json.dumps(record) + "\n")
    print(f"{tid}  priority={priority:7} request_id={record['request_id']}")

print("\nLast line of out/calls.jsonl:")
print(Path("out/calls.jsonl").read_text().splitlines()[-1])
print(f"\nCost: about US${used['in'] * 0.10 / 1e6 + used['out'] * 0.50 / 1e6:.6f}")
