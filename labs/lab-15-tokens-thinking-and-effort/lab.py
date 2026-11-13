# /// script
# requires-python = ">=3.10"
# dependencies = ["anthropic>=2.0.0"]
# ///
"""Lab 15 · Skill 5.1 LLM Fundamentals
Tokens, max_tokens, effort, non-determinism and zero-shot vs few-shot, measured on real calls.

    uv run lab.py                 # live: about 19 small calls on Haiku
    uv run lab.py --offline       # scripted replies, no network
"""
import json
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "kit"))
import ccdvf as K  # noqa: E402

TICKETS = {t["id"]: t for t in K.load_jsonl("tickets.jsonl")}
POLICY = (K.DATA / "policy.md").read_text()
LABELS = ["refund", "replacement", "where_is_my_order", "billing", "other"]
# Kestrel's house conventions: a defective item is routed to "replacement" (policy rule 6) even when the
# customer says "refund", and a question about an existing refund is "billing". Only the examples show this.
EXPECTED = {"T-201": "replacement", "T-206": "replacement", "T-208": "replacement", "T-211": "billing", "T-202": "where_is_my_order"}
EXAMPLES = [   # multi-shot as real turns: each example is a user ticket and the assistant's answer, in the exact format wanted
    ("My headlamp stopped working after a week. I want my money back.", "replacement"),
    ("The zip on my jacket broke on day two. Refund or a new one, whichever is faster.", "replacement"),
    ("You said my refund for the cancelled boots was processed. My card shows nothing yet.", "billing"),
    ("Tracking says delivered yesterday but there is no parcel at my door.", "where_is_my_order"),
    ("Can you gift-wrap my order and add a card?", "other"),
]
REASONING_Q = ("Customer C-1002 asks for a full refund on K-5003 (SGD 649, delivered 2026-11-05, leaks) and also asks whether "
               "the cancelled K-5008 (SGD 120) was refunded. Using the policy, say exactly what an agent may do on each order and why.")


def timed(client, **kw):
    t = time.perf_counter()
    r = K.call(client.messages.create, **kw)
    return r, time.perf_counter() - t


def offline_script():
    est = lambda kw: max(1, len(json.dumps({k: kw.get(k) for k in ("system", "messages", "tools")}, default=str)) // 4)
    s = [lambda kw: K.msg("Refunds within 30 days for defective items; up to SGD 200 without approval.", in_tok=est(kw), out_tok=30),
         K.msg([K.thinking()], "max_tokens", out_tok=24),
         K.msg("K-5003: escalate, over SGD 200. K-5008: check the refund on the cancellation.", out_tok=60),
         K.msg([K.thinking(), K.text("K-5003: the agent may not refund SGD 649 alone (rule 2); escalate with a summary. K-5008: ...")], out_tok=850)]
    s += [K.msg(t, out_tok=25) for t in ("I'm sorry your tent arrived late; we'll make it right.", "Sorry for the late tent, and thank you for waiting.",
                                         "We apologise that your tent was late to arrive.")]
    s += [K.msg(l) for l in ("refund", "refund", "replacement", "refund", "where_is_my_order")]      # zero-shot
    s += [K.msg(l) for l in ("replacement", "replacement", "replacement", "billing", "where_is_my_order")]  # few-shot
    return s


def main():
    args = K.parse(__doc__.splitlines()[1])
    K.title("Lab 15", "Tokens, thinking and effort", K.mode(args))
    client = K.client(args, offline_script())
    spend = 0.0
    system = "You answer questions about this support policy in one or two sentences.\n\n" + POLICY
    msgs = [{"role": "user", "content": "What are the refund rules?"}]

    K.step("1. count tokens before you send (count_tokens is free and uses the model's own tokenizer)")
    predicted = K.call(client.messages.count_tokens, model=args.model, system=system, messages=msgs).input_tokens
    first, _ = timed(client, model=args.model, max_tokens=1000, system=system, messages=msgs)
    spend += K.cost(first.usage, args.model)
    K.show("count_tokens said", predicted)
    K.show("usage.input_tokens after the call", first.usage.input_tokens)
    K.show("words in the request (len(text.split()))", len((system + msgs[0]["content"]).split()))

    K.step("2. max_tokens is a hard ceiling the model doesn't see coming")
    cut, _ = timed(client, model=args.model, max_tokens=24, system=system, messages=[{"role": "user", "content": "List all seven policy rules in full."}])
    spend += K.cost(cut.usage, args.model)
    K.show("stop_reason", cut.stop_reason)
    K.show("text you got", repr(K.text_of(cut)) or "''")

    K.step("3. same model, same question, effort low vs high (adaptive thinking decides how much to think)")
    effort = {}
    for level in ("low", "high"):
        r, secs = timed(client, model=args.model, max_tokens=8000, thinking={"type": "adaptive"}, output_config={"effort": level},
                        system="You are a Kestrel support lead.\n\n" + POLICY, messages=[{"role": "user", "content": REASONING_Q}])
        spend += K.cost(r.usage, args.model)
        effort[level] = (r, secs)
        print(f"  effort={level:<5} output_tokens={r.usage.output_tokens:<6} {secs:5.1f}s  stop_reason={r.stop_reason}")
    print(K.DIM("  Thinking tokens are billed as output tokens, even when the thinking text is not shown."))

    K.step("4. the same prompt three times: sampling makes output non-deterministic")
    outs = []
    for i in range(3):
        r, _ = timed(client, model=args.model, max_tokens=1000, output_config={"effort": "low"},
                     messages=[{"role": "user", "content": "Write a one-sentence apology to a customer whose tent arrived late."}])
        spend += K.cost(r.usage, args.model)
        outs.append(K.text_of(r))
        print(f"  run {i + 1}: {outs[-1]}")
    K.show("distinct answers", f"{len(set(outs))} of 3")

    K.step("5. zero-shot vs few-shot on Kestrel's own labels")
    base = f"Classify the support ticket. Reply with exactly one label from: {', '.join(LABELS)}."
    score = {}
    shots = [m for q, a in EXAMPLES for m in ({"role": "user", "content": f"<ticket>{q}</ticket>"}, {"role": "assistant", "content": a})]
    for mode, prior in (("zero-shot", []), ("few-shot", shots)):
        right, valid = 0, 0
        for tid, want in EXPECTED.items():
            r, _ = timed(client, model=args.model, max_tokens=1000, output_config={"effort": "low"}, system=base,
                         messages=prior + [{"role": "user", "content": f"<ticket>{TICKETS[tid]['body']}</ticket>"}])
            spend += K.cost(r.usage, args.model)
            got = re.sub(r"<[^>]+>|[.`*\"']", "", K.text_of(r)).strip().lower()
            valid += got in LABELS
            right += got == want
            print(f"  {mode:<9} {tid}  want {want:<18} got {got[:30]}")
        score[mode] = (right, valid)
    for mode, (right, valid) in score.items():
        K.show(mode, f"{right}/{len(EXPECTED)} match Kestrel's labels, {valid}/{len(EXPECTED)} valid labels")
    K.show("estimated spend (USD)", f"{spend:.5f}")

    K.step("evidence")
    actual = first.usage.input_tokens
    K.check(abs(predicted - actual) <= max(30, 0.1 * actual), "count_tokens predicted usage.input_tokens to within 10% before anything was spent")
    K.check(cut.stop_reason == "max_tokens", "a tiny max_tokens ended the reply with stop_reason max_tokens, not an error")
    K.check(all(r.stop_reason == "end_turn" for r, _ in effort.values()), "both effort levels finished the same question")
    K.check(len(outs) == 3 and all(outs), "the same prompt ran three times and every run answered")
    K.check(all(v[1] > 0 for v in score.values()), "zero-shot and few-shot were scored on the same tickets")
    lo, hi = effort["low"][0].usage.output_tokens, effort["high"][0].usage.output_tokens
    print(K.DIM(f"\nhigh/low output tokens: {hi / max(lo, 1):.1f}x. Fast mode is different: same model and effort, faster output, premium price (Opus 5.5)."))
    K.finish("Count tokens before you send, read stop_reason, tune effort before switching models, measure rates not single runs, and use examples to teach your own conventions.")


if __name__ == "__main__":
    main()
