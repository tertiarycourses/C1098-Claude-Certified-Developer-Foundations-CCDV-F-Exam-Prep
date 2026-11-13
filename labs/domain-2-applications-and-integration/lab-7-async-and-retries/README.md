# Lab 2.7 · Ten tickets at once, retries on, one refund only

**Domain 2 · Applications and Integration · Skill 2.4 Software Engineering Foundations (7.4%)** · In class · about 15 minutes · Model: `claude-haiku-5-5`

Kestrel's worker labels tickets one at a time and sometimes refunds a customer twice. You run ten calls concurrently with a limit on how many are in flight, then make a retried refund safe with an idempotency key.

## What you will learn

- How to run calls concurrently with `AsyncAnthropic` and `asyncio.gather`, capped by a `Semaphore` so you stay inside rate limits.
- Which errors the SDK retries for you (connection errors, 408, 409, 429, 5xx including 529) and which it never retries (400, 401, 403, 404).
- Why a timed-out POST is dangerous to retry, and how an idempotency key makes the retry safe.

## Files in this folder

| File | What it does |
|---|---|
| `async_calls.py` | Part 1 labels 10 tickets concurrently (at most 3 in flight). Part 2 retries a refund whose first response is lost |

## Before you start

Finish the one-time setup in [labs/README.md](../../README.md): `uv` installed, the `.venv` created with the requirements, and your key in `labs/.env`. Then open a terminal in this folder and activate the environment:

```bash
cd labs/domain-2-applications-and-integration/lab-7-async-and-retries
source ../../.venv/bin/activate        # Windows PowerShell: ..\..\.venv\Scripts\Activate.ps1
```

## Steps

1. Open `async_calls.py` and find `anthropic.AsyncAnthropic(max_retries=3)` and `asyncio.Semaphore(3)`. The first retries temporary failures with backoff; the second caps the calls in flight.

2. Run the safe design with `python async_calls.py`.

```bash
python async_calls.py
```

What you should see: ten labels, a wall-clock time well below the one-by-one total, `peak in flight: 3`, then a refund that times out, is retried, and is written once: `PASS - one refund despite the retry`.

3. Find `PaymentsService.refund()`. Its first response is lost after the refund is written: the worker can't tell whether the refund happened.

4. Find `key = "refund:T-201:K-5001"`. The key is built from the ticket and the order, so it is the same on every attempt, and the service returns the first result instead of refunding again.

5. Run the tempting design with `python async_calls.py --no-key`.

```bash
python async_calls.py --no-key
```

What you should see: the same retry, but two refunds are written: `FAIL - the customer was refunded twice`.

## Run it

```bash
python async_calls.py
python async_calls.py --no-key
```

## Change one thing

Change `asyncio.Semaphore(3)` to `asyncio.Semaphore(10)` and run it again. The wall-clock time drops, and the peak in flight rises to 10. On a real account, a higher cap runs into rate limits (429), which the SDK retries with backoff: pick the cap your limits allow.

## Check yourself

- A refund call times out and the worker retries it. Why might the customer be refunded twice? *A timeout doesn't say whether the server acted. If the first refund was written and the response was lost, the retry writes a second one.*
- Which of these should your code retry: 400, 401, 429, 529? *429 and 529, with backoff. 400 and 401 fail the same way every time: fix the request or the key instead.*

## Exam angle

An original exam-style question for this lab, written for this course from the exam guide. It is not a real exam item. Pick an answer before you read on.

Kestrel's refund worker calls a payments API with POST /refunds. A call times out, the worker retries, and the customer is refunded twice. What change prevents this while keeping automatic retries?

- **A.** Stop retrying failed calls and send every timeout to a person, who checks the payments dashboard before refunding.
- **B.** Send an idempotency key built from the ticket and order on every attempt, so the payments service refunds once.
- **C.** Change the refund call from POST to GET, because GET requests are idempotent and safe to retry any number of times.
- **D.** Raise the request timeout to ten minutes, so the payments API always has time to answer and the worker never retries.

**Answer: B.** POST isn't idempotent, and a timeout doesn't say whether the refund was written. The same key on each attempt returns the first result.

Why A fails: Safe but slow: it gives up automatic recovery from the many failures that are safe to retry. Why C fails: GET must not change state. Relabelling a refund as GET breaks HTTP semantics and dedupes nothing. Why D fails: Delays the problem: a response can still be lost after the server has acted.

More practice: the full timed practice exam (53 items, 120 minutes) at https://exams.tertiaryinfotech.com/practice-exams/anthropic/anthropic-ccdv-foundations
