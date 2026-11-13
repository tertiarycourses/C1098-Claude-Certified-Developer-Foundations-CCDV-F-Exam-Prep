# /// script
# requires-python = ">=3.10"
# dependencies = ["anthropic>=2.0.0"]
# ///
"""Lab 18 · Skill 5.4 Cost and Token Management
Cache a long, stable prefix, prove it from the usage fields, and price 1,000 tickets four ways.

    uv run lab.py                 # live: two calls share a cached policy + catalogue prefix
    uv run lab.py --naive         # live, a timestamp at the top of the system prompt (silent invalidator)
    uv run lab.py --offline       # scripted replies, no network
"""
import datetime
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "kit"))
import ccdvf as K  # noqa: E402

HERE = Path(__file__).resolve().parent
PREFIX = ("You are the Kestrel Outfitters support agent. Answer in two sentences or fewer, from the policy and catalogue only.\n\n"
          + (K.DATA / "policy.md").read_text() + "\n\n" + (HERE / "catalogue.md").read_text())
QUESTIONS = ["Which tent would you suggest for two people who want the lightest pack, and what else do they need to pitch it?",
             "Is the 400 lm headlamp safe to use in heavy rain?"]
N = 1000        # tickets in the cost model
MIN_CACHE = 512  # minimum cacheable prefix on current models; shorter prefixes silently don't cache


def system_blocks(naive):
    """Stable content first, one cache breakpoint at its end. The naive version puts a timestamp in front of it."""
    text = (f"Current time: {datetime.datetime.now().isoformat()}\n\n" if naive else "") + PREFIX
    return [{"type": "text", "text": text, "cache_control": {"type": "ephemeral"}}]   # 5-minute cache, refreshed on each hit


def offline_script(prefix_tokens):
    def reply(kw, first):
        naive = kw["system"][0]["text"].startswith("Current time")
        hit = (not naive) and not first
        return K.msg("The KT-201 Ultralight 2P (1.3 kg); it pitches with trekking poles, such as the KL-706 pair.", in_tok=30, out_tok=45,
                     cache_write=0 if hit else prefix_tokens, cache_read=prefix_tokens if hit else 0)
    return [lambda kw: reply(kw, True), lambda kw: reply(kw, False)]


def price(model, P, Q, O):
    """USD for N tickets that share a P-token prefix, each with Q fresh input tokens and O output tokens."""
    pin, pout = (p / 1e6 for p in K.PRICES[model])
    read = K.CACHE_READ.get(model, 0.1)
    none = N * (P + Q) * pin + N * O * pout
    cached = P * 1.25 * pin + (N - 1) * P * read * pin + N * Q * pin + N * O * pout   # one 5-min write, then reads
    return {"no cache": none, "cache": cached, "batch": none * 0.5, "batch + cache": cached * 0.5}


def main():
    args = K.parse(__doc__.splitlines()[1], lambda p: p.add_argument("--naive", action="store_true"))
    K.title("Lab 18", "Cost and prompt caching", K.mode(args) + (", NAIVE: timestamp in the system prompt" if args.naive else ", stable prefix"))
    client = K.client(args, offline_script(1400))

    K.step("1. size the prefix before relying on the cache")
    prefix_tokens = K.call(client.messages.count_tokens, model=args.model, system=system_blocks(False),
                           messages=[{"role": "user", "content": "x"}]).input_tokens
    K.show("prefix + one-word question, tokens", f"{prefix_tokens} (minimum cacheable prefix: {MIN_CACHE})")

    K.step("2. two tickets, same prefix")
    usage, spend = [], 0.0
    for i, q in enumerate(QUESTIONS, 1):
        r = K.call(client.messages.create, model=args.model, max_tokens=1000, output_config={"effort": "low"},
                   system=system_blocks(args.naive), messages=[{"role": "user", "content": q}])
        u = r.usage
        usage.append(u)
        spend += K.cost(u, args.model)
        print(f"  call {i}: cache_creation_input_tokens={u.cache_creation_input_tokens:<6} cache_read_input_tokens={u.cache_read_input_tokens:<6} "
              f"input_tokens={u.input_tokens:<5} output_tokens={u.output_tokens}")
        print(K.DIM(f"          {K.text_of(r)[:110]}"))
    K.show("estimated spend (USD)", f"{spend:.5f}")

    K.step(f"3. cost model: {N:,} tickets inside the cache lifetime, from the measured token counts")
    P = max(usage[0].cache_creation_input_tokens + usage[0].cache_read_input_tokens, prefix_tokens)
    Q = round(sum(u.input_tokens for u in usage) / len(usage))
    O = round(sum(u.output_tokens for u in usage) / len(usage))
    K.show("per ticket", f"prefix P={P}, fresh input Q={Q}, output O={O}")
    print(f"  {'model':<19}{'no cache':>10}{'cache':>10}{'batch':>10}{'batch + cache':>15}{'cache saves':>13}")
    table = {}
    for model in ("claude-haiku-5-5", "claude-sonnet-5-5"):
        c = table[model] = price(model, P, Q, O)
        print(f"  {model:<19}" + "".join(f"{c[k]:>{w}.2f}" for k, w in (("no cache", 10), ("cache", 10), ("batch", 10), ("batch + cache", 15)))
              + f"{1 - c['cache'] / c['no cache']:>12.0%}")
    print(K.DIM("  Batch is 50% off and stacks with caching; batch cache hits are best effort, so read that column as the best case."))

    K.step("evidence")
    second = usage[1]
    K.check(prefix_tokens >= MIN_CACHE, f"the prefix is above the {MIN_CACHE}-token minimum, so it can cache")
    K.check(all(c["cache"] < c["no cache"] for c in table.values()), "the cost model shows caching cheaper than no caching on both models")
    if args.naive:
        K.check(second.cache_read_input_tokens == 0, "the timestamp changed the prefix, so call 2 read nothing from the cache")
        print(K.YELLOW("\nNaive: both calls paid for a cache write and no call read from it. No error, just a higher bill."))
    else:
        K.check(usage[0].cache_creation_input_tokens > 0 or usage[0].cache_read_input_tokens > 0, "call 1 wrote the prefix to the cache (or found it warm)")
        K.check(second.cache_read_input_tokens > 0, "call 2 read the prefix from the cache (cache_read_input_tokens > 0)")
    K.finish("Put stable content first and one breakpoint after it; keep timestamps and ids out of the prefix; verify with cache_read_input_tokens.")


if __name__ == "__main__":
    main()
