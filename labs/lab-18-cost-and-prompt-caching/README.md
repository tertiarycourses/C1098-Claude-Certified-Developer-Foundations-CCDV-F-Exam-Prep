# Lab 18 · Cost and prompt caching

**Domain 5 · Model Selection and Optimization · Skill: Cost and Token Management (2.8%)** · In class · about 15 minutes

Every Kestrel ticket is answered with the same long policy and product catalogue in front of it. You cache that prefix, prove the cache works from the `usage` fields, price 1,000 tickets four ways, and then break the cache with one timestamp.

## The exam question

Kestrel added `cache_control` to its 2,500-token system prompt (policy plus catalogue). A week later the bill has not moved. The logs show about 2,500 `cache_creation_input_tokens` on every request and `cache_read_input_tokens: 0`. The system prompt starts with `Today is {date} {time}. Request id {uuid}.` What is the fix?

- **A.** Switch the cache to the 1-hour lifetime, so the cached system prompt survives between requests instead of expiring.
- **B.** Move the date, time and request id after the cache breakpoint, so the prefix is identical on every call.
- **C.** Add more `cache_control` breakpoints inside the system prompt, so the policy and the catalogue are each cached on their own.
- **D.** Shorten the system prompt below 512 tokens, so each cache write is cheaper and the prefix is quicker to match.

**Answer: B.** Caching is a prefix match: anything that changes near the start invalidates everything after it, so a per-request timestamp forces a fresh write on every call.

Why A fails: Same broken prefix, and each write costs more. Why C fails: Every breakpoint sits after the changing text, so none can match. Why D fails: Below the minimum nothing caches at all.

## What you will see

| | |
|---|---|
| Tempting design | `--naive`: a timestamp at the top of the system prompt. Every request succeeds; the cache is written each time and never read. |
| Right design | Stable content first (instructions, policy, catalogue) with one breakpoint after it; the question goes in the user message. |
| Evidence | Prefix size from `count_tokens`, then `cache_creation_input_tokens` on call 1 and `cache_read_input_tokens` on call 2, and a cost table per 1,000 tickets: no cache, cache, batch, batch + cache. |

## Run it

From this folder:

```bash
uv run lab.py --offline          # scripted replies: free, no sign-in
uv run lab.py                    # live: two tickets share a cached prefix
uv run lab.py --naive            # live: a timestamp breaks the cache
```

Live runs need `ant auth login` once (see [the labs README](../README.md)). A live run costs about 0.05 US cents on `claude-haiku-5-5`.

## Steps

1. Open `catalogue.md`. With the policy, it makes a prefix of about 2,500 tokens: well above the 512-token minimum. A shorter prefix would silently not cache.
2. Read `system_blocks()` in `lab.py`: one `cache_control: {"type": "ephemeral"}` at the end of the stable text (5-minute lifetime, refreshed each time it is read).
3. Run it live. Call 1 shows `cache_creation_input_tokens` (written at 1.25x the input price). Call 2 shows `cache_read_input_tokens` (read at about 0.1x on Haiku, 0.05x on Sonnet 5.5 and Opus 5.5).
4. Read the cost table. It uses your measured token counts. Caching saves most of the input cost; batch halves everything, and stacks with caching.
5. Run `uv run lab.py --naive`. Same answers, both calls write the cache, neither reads it. Nothing errors: the only signal is the `usage` fields.

## Check yourself

- Name two silent cache invalidators besides a timestamp. *A request id or user name in the system prompt; a tool list that changes order or content between calls; JSON with unstable key order; switching model or thinking/effort settings.*
- A prefix is read about three times an hour, 20 minutes apart. 5-minute or 1-hour cache? *1-hour. A 5-minute entry expires between reads, so you pay for a write each time; the 1-hour write costs 2x but is then read.*

## Change one thing

Move the timestamp from the start of the system prompt to the end of the user message in `--naive` mode (edit `system_blocks()` and the `messages` line). Rerun `--naive`. Call 2 reads from the cache again: the timestamp is still there, but after the breakpoint.

## Files

- `lab.py`: the cached request, the usage evidence and the cost model.
- `catalogue.md`: the Kestrel product catalogue that makes the prefix long enough to cache.
- `../kit/ccdvf.py`: shared helpers (sign-in, offline replies, prices, cost, checks).
- `../kit/data/policy.md`: the support policy at the top of the prefix.
