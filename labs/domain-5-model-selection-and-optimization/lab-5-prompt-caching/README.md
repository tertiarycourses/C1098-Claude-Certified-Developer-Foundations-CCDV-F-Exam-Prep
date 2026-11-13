# Lab 5.5 · Cache the policy prefix and prove it on the bill

**Domain 5 · Model Selection and Optimization · Skill 5.4 Cost and Token Management (2.8%)** · In class · about 15 minutes · Model: `claude-haiku-5-5`

Every Kestrel ticket is answered with the same instructions, policy and product catalogue: about 3,600 tokens resent on every call. You put a `cache_control` breakpoint after that stable prefix, prove with the usage fields that calls 2 and 3 read it from the cache, then break the cache on purpose and price 1,000 tickets both ways.

## What you will learn

- How prompt caching works: the API stores everything up to the breakpoint, and later calls with the identical prefix read it at about a tenth of the input price.
- How to prove it: `cache_creation_input_tokens` on the first call, `cache_read_input_tokens` after that.
- The silent failure: anything that changes at the top of the prompt (a timestamp, a request id) means every call writes and none reads, with no error.
- The minimum: a prefix under 512 tokens does not cache on Haiku 5.5.

## Files in this folder

| File | What it does |
|---|---|
| `catalogue.md` | The Kestrel product catalogue: part of the stable prefix |
| `caching.py` | Sends three questions with the cached prefix, prints fresh, cache-write, cache-read and output tokens per call, and prices 1,000 tickets with and without caching; `--timestamp` puts the time at the top of the prompt |

## Before you start

Finish the one-time setup in [labs/README.md](../../README.md): `uv` installed, the `.venv` created with the requirements, and your key in `labs/.env`. Then open a terminal in this folder and activate the environment:

```bash
cd labs/domain-5-model-selection-and-optimization/lab-5-prompt-caching
source ../../.venv/bin/activate        # Windows PowerShell: ..\..\.venv\Scripts\Activate.ps1
```

## Steps

1. Open `caching.py` and find the `system=[...]` block: one text block holding the prefix, with `"cache_control": {"type": "ephemeral"}`. The question goes in `messages`, after the breakpoint.

2. Run it with `python caching.py`.

```bash
python caching.py
```

What you should see: call 1 shows about 3,600 tokens under `Cache write`, calls 2 and 3 show the same number under `Cache read`, and "Cache working: YES". If you ran it in the last 5 minutes, call 1 reads the cache too.

3. Compare the `US$` column: calls 2 and 3 cost a fraction of call 1, because the prefix is billed at about 0.1x instead of 1x (the write costs 1.25x).

4. Read the 1,000-ticket table at the bottom: no cache, cache, and batch plus cache.

5. Break the cache on purpose with `python caching.py --timestamp`.

```bash
python caching.py --timestamp
```

What you should see: every call writes the cache and `Cache read` stays at 0, then "Cache working: NO". Every call succeeds, so nothing warns you. Only the usage fields show it.

## Run it

```bash
python caching.py
python caching.py --timestamp
```

## Change one thing

Move the timestamp after the breakpoint: in the `--timestamp` branch, leave `system_text = prefix` and add the time to the user message instead (`"content": f"Current time: ... {q}"`). Run `python caching.py --timestamp` again and the cache reads come back.

## Check yourself

- `cache_control` is set but `cache_read_input_tokens` is always 0. What do you look for? *Something in the prefix that changes on every call (a timestamp, a request id, tools in a different order) or a prefix under the 512-token minimum.*
- Where does content that changes per request belong? *After the last breakpoint, usually in the user message.*

## Exam angle

An original exam-style question for this lab, written for this course from the exam guide. It is not a real exam item. Pick an answer before you read on.

Kestrel added cache_control to its 2,500-token system prompt. The bill hasn't moved: every request shows about 2,500 cache_creation_input_tokens and cache_read_input_tokens 0. The prompt starts 'Today is {date} {time}. Request id {uuid}.' What is the fix?

- **A.** Switch the cache to the 1-hour lifetime, so the cached system prompt survives between requests instead of expiring.
- **B.** Add more cache_control breakpoints inside the system prompt, so the policy and the catalogue are each cached on their own.
- **C.** Move the date, time and request id after the cache breakpoint, so the prefix is identical on every call.
- **D.** Shorten the system prompt below 512 tokens, so each cache write is cheaper and the prefix is quicker to match.

**Answer: C.** Caching is a prefix match: anything that changes near the start invalidates what follows, so a per-request timestamp forces a write on every call.

Why A fails: Same broken prefix, and each write costs more. Why B fails: Every breakpoint sits after the changing text, so none can match. Why D fails: Below the minimum nothing caches at all.

More practice: the full timed practice exam (53 items, 120 minutes) at https://exams.tertiaryinfotech.com/practice-exams/anthropic/anthropic-ccdv-foundations
