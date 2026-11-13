# /// script
# requires-python = ">=3.10"
# dependencies = ["anthropic>=2.0.0"]
# ///
"""Lab 13 · Skill 4.1 Debugging and Error Handling
Name each failure first, then pick its recovery: retry, fix the request, re-auth, continue, or stop.

    uv run lab.py                 # live: provokes 404, 400, 401, a timeout and max_tokens for real
    uv run lab.py --naive         # live, the tempting design: retry everything, trust any HTTP 200
    uv run lab.py --offline       # scripted replies, no network
"""
import random
import sys
import time
from pathlib import Path
from types import SimpleNamespace as NS

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "kit"))
import ccdvf as K  # noqa: E402

RETRY, FIX, REAUTH, CONTINUE, STOP = "retry with backoff", "fix the request", "re-auth / fix access", "continue", "stop and report"
MAX_ATTEMPTS = 4
POLICY = (K.DATA / "policy.md").read_text()


# ------------------------------------------------------------------ errors we can't provoke safely
class SimError(Exception):
    """Shaped like anthropic.APIStatusError: status_code, type and response.headers."""
    def __init__(self, status, etype, headers=None):
        super().__init__(f"{status} {etype}")
        self.status_code, self.type, self.response = status, etype, NS(headers=headers or {})


class APITimeoutError(Exception):
    """Same class name as the SDK's, so offline runs take the same branch."""


# ------------------------------------------------------------------ step 1: name the failure
def classify_error(e):
    """From the exception's class and status code. Never from matching its message text."""
    if type(e).__name__ in ("APITimeoutError", "APIConnectionError"):
        return "timeout / network", RETRY
    status = getattr(e, "status_code", None)
    headers = getattr(getattr(e, "response", None), "headers", None) or {}
    if status == 429:   # a spend cap also returns 429, but with no retry-after: retrying can't help
        return ("429 rate_limit_error", RETRY) if headers.get("retry-after") else ("429, no retry-after", STOP)
    if status in (500, 504, 529):
        return f"{status} {getattr(e, 'type', '')}", RETRY
    if status in (401, 403):
        return f"{status} {getattr(e, 'type', '')}", REAUTH
    if status in (400, 404, 413):
        return f"{status} {getattr(e, 'type', '')}", FIX
    return f"{status} unexpected", STOP


def classify_response(r):
    """HTTP 200 is not the same as success: read stop_reason."""
    return {"max_tokens": CONTINUE, "pause_turn": CONTINUE, "refusal": STOP}.get(r.stop_reason)


def backoff(attempt, e):
    ra = (getattr(getattr(e, "response", None), "headers", None) or {}).get("retry-after")
    return float(ra) if ra else min(0.5 * 2 ** attempt + random.uniform(0, 0.25), 30)   # honour retry-after first


# ------------------------------------------------------------------ step 2: apply the recovery
def run_case(case, naive):
    res = _run(case, naive)
    res["seen"] = res.pop("first", None) or res["seen"]     # report the first failure, not the final state
    return res


def _run(case, naive):
    kw, attempts, waited, chosen, first = dict(case["request"]), 0, 0.0, None, None
    while attempts < MAX_ATTEMPTS:
        attempts += 1
        try:
            r = case["send"](kw, attempts)
        except Exception as e:
            kind, action = classify_error(e)
            chosen, first = chosen or ("retry everything" if naive else action), first or kind
            rid = getattr(e, "request_id", None)
            if naive or action == RETRY:                 # the naive design retries everything
                if attempts < MAX_ATTEMPTS:
                    waited += backoff(attempts, e)
                    time.sleep(0.05)                     # demo: we count the wait instead of sleeping it
                if action == RETRY and kind.startswith("timeout") and not naive:
                    kw["timeout"] = 60.0                 # retry a timeout with room to finish (or stream)
                continue
            return dict(seen=kind, action=action, attempts=attempts, waited=waited, first=first, outcome="stopped" + (f" (request-id {rid})" if rid else ""))
        action = classify_response(r)
        if naive:                                        # any 200 counts as success
            return dict(seen=f"200, stop_reason={r.stop_reason}", action=chosen or "treated as success", attempts=attempts, waited=waited, first=first, outcome="delivered", resp=r)
        chosen = chosen or action
        if action and not first:
            first = f"200, stop_reason={r.stop_reason}"
        if action == CONTINUE:
            if r.stop_reason == "max_tokens":
                kw["max_tokens"] = case.get("more", 1200)                               # room to finish
            else:
                kw["messages"] = kw["messages"] + [{"role": "assistant", "content": r.content}]   # pause_turn: send it back
            continue
        if action == STOP:
            return dict(seen=f"200, stop_reason={r.stop_reason}", action=STOP, attempts=attempts, waited=waited, outcome="stopped", resp=r)
        return dict(seen=f"200, stop_reason={r.stop_reason}", action=chosen or "none needed", attempts=attempts, waited=waited, first=first, outcome="done", resp=r)
    return dict(seen="gave up", first=first, action=chosen, attempts=attempts, waited=waited, outcome=f"failed after {MAX_ATTEMPTS} attempts")


def sim(*steps):
    """A scripted sequence for errors we can't provoke safely: one item per attempt, the last repeats."""
    def send(kw, n):
        s = steps[min(n, len(steps)) - 1]
        if isinstance(s, Exception):
            raise s
        return s
    return send


def offline_route(kw):
    """What the API would do with each live request in this lab."""
    if kw["model"].startswith("claude-nope"):
        return SimError(404, "not_found_error")
    if not kw["messages"]:
        return SimError(400, "invalid_request_error")
    if kw.get("timeout", 99) < 0.01:
        return APITimeoutError("Request timed out.")
    if kw["max_tokens"] < 64:
        return K.msg([K.thinking()], "max_tokens", out_tok=kw["max_tokens"])
    return K.msg("1) Refund defective items within 30 days. 2) Up to SGD 200 without approval. ...", out_tok=90)


def main():
    args = K.parse(__doc__.splitlines()[1], lambda p: p.add_argument("--naive", action="store_true"))
    K.title("Lab 13", "Error types and recovery", K.mode(args) + (", NAIVE: retry everything" if args.naive else ", classify then recover"))
    client = K.client(args, [offline_route] * 80)
    if hasattr(client, "with_options"):
        client = client.with_options(max_retries=0)      # turn off SDK retries so you see every attempt
    if args.offline:
        bad = K.client(args, [lambda kw: SimError(401, "authentication_error")] * 10)
    else:
        import anthropic
        bad = anthropic.Anthropic(api_key="sk-ant-api03-not-a-real-key-lab13", max_retries=0)

    ask = {"role": "user", "content": "List the seven policy rules, one short line each, in your own words."}
    base = dict(model=args.model, max_tokens=1200, system="You answer questions about this support policy:\n\n" + POLICY, messages=[ask])
    live = lambda c: (lambda kw, n: c.messages.create(**kw))
    ok = K.msg("Done.", out_tok=5)
    cases = [
        dict(name="bad model id", real=True, expect=FIX, send=live(client), request={**base, "model": "claude-nope-9-9"}),
        dict(name="empty messages", real=True, expect=FIX, send=live(client), request={**base, "messages": []}),
        dict(name="bad API key", real=True, expect=REAUTH, send=live(bad), request=base),
        dict(name="timeout", real=True, expect=RETRY, send=live(client), request={**base, "timeout": 0.001}),
        dict(name="answer cut off", real=True, expect=CONTINUE, send=live(client), request={**base, "max_tokens": 16}),
        dict(name="key lacks access", real=False, expect=REAUTH, send=sim(SimError(403, "permission_error")), request=base),
        dict(name="request too large", real=False, expect=FIX, send=sim(SimError(413, "request_too_large")), request=base),
        dict(name="rate limited", real=False, expect=RETRY, send=sim(SimError(429, "rate_limit_error", {"retry-after": "2"}), ok), request=base),
        dict(name="spend cap reached", real=False, expect=STOP, send=sim(SimError(429, "rate_limit_error")), request=base),
        dict(name="server error", real=False, expect=RETRY, send=sim(SimError(500, "api_error"), ok), request=base),
        dict(name="overloaded", real=False, expect=RETRY, send=sim(SimError(529, "overloaded_error"), SimError(529, "overloaded_error"), ok), request=base),
        dict(name="long server-tool turn", real=False, expect=CONTINUE, send=sim(K.msg([K.text("Searching...")], "pause_turn"), ok), request=base),
        dict(name="classifier declined", real=False, expect=STOP, send=sim(K.msg([], "refusal")), request=base),
    ]

    K.step("inject each failure and apply the recovery")
    results, spend = [], 0.0
    for c in cases:
        res = run_case(c, args.naive)
        if res.get("resp") is not None and c["real"]:
            spend += K.cost(res["resp"].usage, args.model)
        results.append((c, res))
        src = "live" if c["real"] and not args.offline else "sim "
        print(f"  {c['name']:<22} {src}  {res['seen']:<30} -> {str(res['action']):<22} attempts={res['attempts']}  {res['outcome']}")

    K.step("evidence")
    wasted = sum(r["attempts"] - 1 for c, r in results if c["expect"] in (FIX, REAUTH, STOP))
    K.show("attempts spent on errors a retry can't fix", wasted)
    K.show("backoff time the design would have waited (s)", f"{sum(r['waited'] for _, r in results):.1f}")
    K.show("estimated spend (USD)", f"{spend:.5f}")
    if args.naive:
        cut = next(r for c, r in results if c["name"] == "answer cut off")
        K.check(all(r["outcome"] for _, r in results), "every case produced an outcome")
        print(K.YELLOW(f"\nNaive: {wasted} attempts thrown at 400/401/403/404/413/spend-cap errors, and the cut-off answer "
                       f"(stop_reason={cut['resp'].stop_reason if cut.get('resp') else '?'}) was delivered as a success."))
    else:
        for c, r in results:
            K.check(r["action"] == c["expect"], f"{c['name']}: chose '{c['expect']}'")
        K.check(all(r["attempts"] == 1 for c, r in results if c["expect"] in (FIX, REAUTH, STOP)), "no retry was spent on an error a retry can't fix")
        K.check(all(r["outcome"] == "done" for c, r in results if c["expect"] in (RETRY, CONTINUE)), "every retryable or continuable case finished")
        print(K.DIM("In production keep the SDK's own retries (max_retries=2) for 429/5xx; this lab turns them off so you see each attempt."))
    K.finish("Retry only what a retry can fix (429 with retry-after, 500, 529, timeouts). Fix 4xx requests, re-auth 401/403, continue max_tokens and pause_turn, stop on refusal.")


if __name__ == "__main__":
    main()
