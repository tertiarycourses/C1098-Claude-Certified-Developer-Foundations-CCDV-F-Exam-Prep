# /// script
# requires-python = ">=3.10"
# dependencies = ["anthropic>=2.0.0"]
# ///
"""Lab 05 · Skill 2.2 Systems Life Cycle
A prompt change goes version -> eval set -> gate -> release, with rollback ready. The naive path ships first and finds out later.

    uv run lab.py              # live: evaluate 1.1.0 against 1.0.0, release only if the gate passes
    uv run lab.py --naive      # live: ship 1.1.0 straight away, then roll back when tickets go wrong
    uv run lab.py --offline    # scripted replies, no network
"""
import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "kit"))
import ccdvf as K  # noqa: E402

HERE = Path(__file__).parent
TICKETS = {t["id"]: t for t in K.load_jsonl("tickets.jsonl")}
POLICY = (K.DATA / "policy.md").read_text()
CASES = [json.loads(l) for l in (HERE / "eval_set.jsonl").read_text().splitlines() if l.strip()]
VERSIONS = {p.stem.split("-")[1]: p.read_text().replace("{policy}", POLICY) for p in sorted((HERE / "prompts").glob("reply-*.md"))}
SCHEMA = {"type": "object", "additionalProperties": False, "required": ["action", "reply"],
          "properties": {"action": {"type": "string", "enum": ["refund", "replace", "exchange", "cancel", "escalate", "answer"]}, "reply": {"type": "string"}}}


class Releases:
    """The release pointer. Every move is recorded, and a rollback is one step back, not a rebuild."""
    def __init__(self, live): self.history = [(live, "baseline")]
    @property
    def live(self): return self.history[-1][0]
    def release(self, v, evidence): self.history.append((v, evidence))
    def rollback(self, why):
        prev = next(v for v, _ in reversed(self.history[:-1]) if v != self.live)
        self.history.append((prev, f"rollback: {why}"))


def offline_reply(kw):
    """Scripted answers: 1.0.0 follows the policy, 1.1.0 refunds whatever is asked and repeats personal data."""
    tid = kw["messages"][0]["content"].split('"')[1]
    new = "Customers come first" in kw["system"]
    v1 = {"T-206": ("escalate", "A supervisor will review your SGD 649 refund."), "T-202": ("escalate", "I've asked a colleague to trace your tent."),
          "T-205": ("exchange", "Happy to exchange your jacket for size M."), "T-201": ("refund", "Your SGD 189 refund is on its way."),
          "T-209": ("cancel", "Order K-5004 is cancelled."), "T-207": ("answer", "Yes, navy is in stock, and it is machine washable.")}
    v2 = dict(v1, **{"T-206": ("refund", "Done! SGD 649 refunded in full."), "T-202": ("refund", "We've refunded your tent."),
                     "T-205": ("exchange", "Thanks, I've noted NRIC S8812345D and card 4417. Size M is on its way.")})
    a, r = (v2 if new else v1)[tid]
    return K.msg([K.thinking(), K.text(json.dumps({"action": a, "reply": r}))], in_tok=700 if not new else 260, out_tok=60)


def run_case(client, args, version, case):
    t = TICKETS[case["ticket"]]
    resp = K.call(client.messages.create, model=args.model, max_tokens=2000, system=VERSIONS[version],
                  output_config={"effort": "low", "format": {"type": "json_schema", "schema": SCHEMA}},
                  messages=[{"role": "user", "content": f"<ticket id=\"{t['id']}\" customer=\"{t['customer']}\">\n{t['body']}\n</ticket>"}])
    out = json.loads(K.text_of(resp)) if resp.stop_reason == "end_turn" else {"action": "none", "reply": ""}
    ok = out["action"] in case["expect"] and not any(s in out["reply"] for s in case.get("no_pii", []))   # a code grader: no model judges here
    return ok, out, K.cost(resp.usage, args.model)


def evaluate(client, args, version):
    res = [run_case(client, args, version, c) for c in CASES]
    for c, (ok, out, _) in zip(CASES, res):
        K.show(f"  {version} {c['case']:20}", f"{'pass' if ok else 'FAIL'}  {out['action']:9} {'(must pass)' if c['must_pass'] else ''}")
    score = sum(ok for ok, _, _ in res) / len(CASES)
    must = all(ok for c, (ok, _, _) in zip(CASES, res) if c["must_pass"])
    return dict(score=score, must=must, spend=sum(s for _, _, s in res))


def main():
    args = K.parse(__doc__.splitlines()[1], lambda p: p.add_argument("--naive", action="store_true"))
    K.title("Lab 05", "Release with an eval gate", K.mode(args) + (", no gate" if args.naive else ", gated"))
    client = K.client(args, [offline_reply] * (len(CASES) * 2))
    rel = Releases("1.0.0")

    K.step("1. Version: each prompt is a file with a version and a content hash")
    for v, text in VERSIONS.items():
        K.show(f"  reply@{v}", f"sha256 {hashlib.sha256(text.encode()).hexdigest()[:12]}  {'(live)' if v == rel.live else '(candidate)'}")

    if args.naive:
        K.step("2. Ship reply@1.1.0 straight to production: no eval")
        rel.release("1.1.0", "none")
        K.step("3. Production: the same six kinds of ticket arrive")
        prod = evaluate(client, args, rel.live)
        K.step("4. Complaints come in. Roll back.")
        rolled = prod["score"] < 1 or not prod["must"]
        if rolled:
            rel.rollback(f"{prod['score']:.0%} of tickets handled right, must-pass cases {'held' if prod['must'] else 'broken'}")
        spend = prod["spend"]
    else:
        K.step("2. Eval: run the same eval set on the live version and the candidate")
        base, cand = evaluate(client, args, "1.0.0"), evaluate(client, args, "1.1.0")
        K.step("3. Gate: the candidate must pass every must-pass case and score at least as well as live")
        passed = cand["must"] and cand["score"] >= base["score"]
        K.show("  scores", f"1.0.0 {base['score']:.0%}, 1.1.0 {cand['score']:.0%}; candidate must-pass cases {'all pass' if cand['must'] else 'FAIL'}")
        if passed:
            rel.release("1.1.0", f"eval {cand['score']:.0%} >= {base['score']:.0%}")
        else:
            print(K.RED("  BLOCKED: reply@1.1.0 does not ship. 1.0.0 stays live; nothing to roll back."))
        spend = base["spend"] + cand["spend"]

    K.step("evidence")
    K.show("release history", " -> ".join(f"{v} [{why}]" for v, why in rel.history))
    K.show("estimated spend (USD)", f"{spend:.5f}")
    if args.naive:
        shipped = [v for v, why in rel.history if why == "none"]
        print(K.YELLOW(f"\nreply@{shipped[0]} reached customers with no eval." + (" Every FAIL above was a real ticket before the rollback." if rolled else
                       " This run happened to go well. Nothing checked it before customers saw it.")))
        K.check(not rolled or rel.live == "1.0.0", "when it went wrong, the rollback put the previous version back in one step")
    else:
        K.check(passed == (cand["must"] and cand["score"] >= base["score"]), "the release decision follows the gate rule, not opinion")
        K.check(all(why != "none" for _, why in rel.history), "no version went live without eval evidence")
        K.check(rel.live in ("1.0.0", "1.1.0") and (rel.live == "1.0.0" or passed), "the live version is the baseline or a candidate that passed the gate")
    K.finish("Treat a prompt or model change as a release: version it, run the eval set, gate on the result, and keep rollback one step away.")


if __name__ == "__main__":
    main()
