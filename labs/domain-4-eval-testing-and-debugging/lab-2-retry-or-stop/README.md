# Lab 4.2 · Retry what can recover, stop on the rest

**Domain 4 · Eval, Testing, and Debugging · Skill 4.1 Debugging and Error Handling (2.6%)** · In class · about 15 minutes · Model: `claude-haiku-5-5`

Some errors go away if you wait; others fail the same way forever. You watch the Python SDK retry the first kind for you, stop at once on the second, and meet a third case that is not an error at all: a reply cut off by `max_tokens`.

## What you will learn

- Which errors the SDK retries with backoff (429, 529, 500 and connection errors) and how many times (`max_retries`, 2 by default).
- Which errors to stop on and fix: 400 (the request), 401 (the key), 404 (the model id or URL).
- That `stop_reason: max_tokens` arrives as HTTP 200 with no exception: your code has to check it.

## Files in this folder

| File | What it does |
|---|---|
| `retry_or_stop.py` | Part 1 runs the SDK against a scripted stand-in API on your own machine that returns 429, 529, 500, 400, 401 and 404 and counts every attempt. Part 2 makes two real calls: a model-id typo and a reply cut off by `max_tokens` |

## Before you start

Finish the one-time setup in [labs/README.md](../../README.md): `uv` installed, the `.venv` created with the requirements, and your key in `labs/.env`. Then open a terminal in this folder and activate the environment:

```bash
cd labs/domain-4-eval-testing-and-debugging/lab-2-retry-or-stop
source ../../.venv/bin/activate        # Windows PowerShell: ..\..\.venv\Scripts\Activate.ps1
```

## Steps

1. Open `retry_or_stop.py` and find `SCENARIOS`. Each one lists the status codes the stand-in returns on attempt 1, 2, 3; after the list it answers 200.

2. Run the script with `python retry_or_stop.py`.

```bash
python retry_or_stop.py
```

What you should see: a Part 1 table where the 429 and 529 scenarios end `OK after retries` (2 and 3 attempts), the 500 scenario fails after 3 attempts, and 400, 401 and 404 fail after exactly 1 attempt.

3. Look at the `Attempts` column. The SDK retried only the errors that can recover. With `max_retries=2`, that is at most 3 attempts in total.

4. Find `decide()`. It is the policy your code applies after the SDK gives up: retry later for capacity errors, stop and fix for 400, 401 and 404.

5. Read Part 2. The real API returns `NotFoundError (404)` for the model-id typo, with a request id. Then a call with `max_tokens=60` returns HTTP 200 and `stop_reason = max_tokens`: no exception, but the reply is cut off mid-sentence.

## Run it

```bash
python retry_or_stop.py
```

## Change one thing

Change `max_retries=2` to `max_retries=0` in the `local = anthropic.Anthropic(...)` line and run `python retry_or_stop.py` again. Now the 429 and 529 scenarios fail on the first attempt: the SDK's built-in retries were doing real work. Set it back to 2.

## Check yourself

- A summariser retries every exception five times. A model-id typo ships. What happens? *Every request fails five times instead of once: more load, a longer queue, and the same 404. Fail fast on 400 and 404.*
- A reply ends mid-sentence but no exception was raised. What do you check? *`stop_reason`. `max_tokens` means the cap cut it off: raise `max_tokens` or ask Claude to continue.*

## Exam angle

An original exam-style question for this lab, written for this course from the exam guide. It is not a real exam item. Pick an answer before you read on.

Kestrel's ticket summariser retries any exception five times. After a deploy, a typo in the model id makes every request fail, with five attempts per ticket and a growing queue. Some summaries also end mid-sentence on HTTP 200. Which change fixes both?

- **A.** Raise the retry count to 10 with longer exponential backoff, so every request has more time to succeed once the API recovers.
- **B.** Move the summariser to a larger model, which fails less often and writes complete summaries instead of stopping mid-sentence.
- **C.** Catch every exception and return an empty summary, so one bad request never blocks the queue and gaps can be reviewed later.
- **D.** Retry 429, 500, 529 and timeouts with backoff, fail fast on 400 and 404, and continue a reply that stopped on max_tokens.

**Answer: D.** A 404 fails the same way every time, so retries only add load. The cut-off summaries are HTTP 200 with stop_reason max_tokens: give room or continue.

Why A fails: Retries the 404 even more and still ignores stop_reason. Why B fails: Changes neither cause: a bad model id and a token budget. Why C fails: Hides both failures from the people who must fix them.

More practice: the full timed practice exam (53 items, 120 minutes) at https://exams.tertiaryinfotech.com/practice-exams/anthropic/anthropic-ccdv-foundations
