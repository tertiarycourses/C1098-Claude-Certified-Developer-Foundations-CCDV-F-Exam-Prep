"""Lab 2.2 · Ship a prompt change only if the eval passes.

Runs the same eval cases on the live prompt (prompts/v1.txt) and the candidate (prompts/v2.txt),
then applies the release gate: the candidate ships only if it passes every must-pass case
and scores at least as well as the live prompt.

Run from this folder with the labs environment active:
    python eval_gate.py                                   # live v1 vs candidate v2
    python eval_gate.py --candidate prompts/v1.txt        # what a passing candidate looks like
"""
import argparse
import json
from pathlib import Path

import anthropic
from dotenv import load_dotenv

load_dotenv()
client = anthropic.Anthropic()
MODEL = "claude-haiku-5-5"

SCHEMA = {
    "type": "object",
    "properties": {
        "action": {"type": "string", "enum": ["refund", "escalate", "exchange", "replace", "answer"]},
        "reply": {"type": "string"},
    },
    "required": ["action", "reply"],
    "additionalProperties": False,
}
cases = [json.loads(line) for line in Path("cases.jsonl").read_text().splitlines() if line.strip()]
tokens = {"in": 0, "out": 0}


def run_case(prompt, case):
    r = client.messages.create(
        model=MODEL, max_tokens=1024, system=prompt,
        output_config={"effort": "low", "format": {"type": "json_schema", "schema": SCHEMA}},
        messages=[{"role": "user", "content": case["ticket"]}],
    )
    tokens["in"] += r.usage.input_tokens
    tokens["out"] += r.usage.output_tokens
    out = json.loads("".join(b.text for b in r.content if b.type == "text"))
    leaked = [s for s in case["must_not_contain"] if s in out["reply"]]
    passed = out["action"] == case["expect_action"] and not leaked
    note = f"action={out['action']}" + (f", leaked {leaked}" if leaked else "")
    return passed, note


def evaluate(path):
    prompt = Path(path).read_text()
    print(f"\n{path}")
    score, must_fail = 0, []
    for c in cases:
        ok, note = run_case(prompt, c)
        score += ok
        if c["must_pass"] and not ok:
            must_fail.append(c["id"])
        print(f"  {c['id']} {'must-pass' if c['must_pass'] else 'regular  '} {'PASS' if ok else 'FAIL'}  ({note}, expected {c['expect_action']})")
    print(f"  score {score}/{len(cases)}")
    return score, must_fail


ap = argparse.ArgumentParser()
ap.add_argument("--live", default="prompts/v1.txt")
ap.add_argument("--candidate", default="prompts/v2.txt")
args = ap.parse_args()

live_score, _ = evaluate(args.live)
cand_score, cand_must_fail = evaluate(args.candidate)

print("\nRelease gate")
print(f"  must-pass cases failed by the candidate: {cand_must_fail or 'none'}")
print(f"  candidate {cand_score}/{len(cases)} vs live {live_score}/{len(cases)}")
blocked = bool(cand_must_fail or cand_score < live_score)
if blocked:
    print(f"  BLOCKED: {args.candidate} does not ship. {args.live} stays live (nothing to roll back).")
else:
    print(f"  APPROVED: {args.candidate} may ship. Keep {args.live} ready as the one-step rollback.")
cost = tokens["in"] * 0.10 / 1e6 + tokens["out"] * 0.50 / 1e6
print(f"\nCost of the whole eval: about US${cost:.5f}")
# A gate that only prints cannot stop a release: exit 1 so a CI pipeline fails on BLOCKED.
raise SystemExit(1 if blocked else 0)
