# Lab 08 · Async, retries, safe JSON and idempotency

**Domain 2 · Applications and Integration · Skill: Software Engineering Foundations (7.4%)** · In class · about 15 minutes

Six tickets triaged at once with `AsyncAnthropic`, under a semaphore. Some calls fail on purpose so you can watch the retry code decide what to retry. Then a refund goes through a payments API that loses its first response, and an idempotency key stops the second refund.

## The exam question

Kestrel's refund worker calls a payments API with `POST /refunds`. A call times out, the worker retries, and the customer is refunded twice. What change prevents this while keeping automatic retries?

- **A.** Stop retrying failed calls and send every timeout to a person, who checks the payments dashboard before refunding.
- **B.** Change the refund call from POST to GET, because GET requests are idempotent and safe to retry any number of times.
- **C.** Raise the request timeout to ten minutes, so the payments API always has time to answer and the worker never has to retry.
- **D.** Send an idempotency key built from the ticket and order on every attempt, so the payments service applies the refund once.

**Answer: D.** POST isn't idempotent, and a timeout doesn't say whether the refund was written. The same key on each attempt returns the first result.

Why A fails: Safe but slow: it gives up automatic recovery from the many failures that are safe to retry. Why B fails: GET must not change state. Relabelling a refund as GET breaks HTTP semantics and dedupes nothing. Why C fails: Delays the problem: responses can still be lost after the server has acted.

## What you will see

| | |
|---|---|
| Tempting design | Retry a timed-out refund POST with no key, so a lost response becomes a second refund. |
| Right design | Async calls under a semaphore, backoff on 429, 5xx and 529 only, safe JSON parsing, and an idempotency key on the refund. |
| Evidence | Peak in flight never above 3; the injected 429, 529 and 500 retried and completed; the injected 400 not retried; a cut-off reply (offline) sent to a person; one refund in the ledger despite the retry. |

## Run it

From this folder:

```bash
uv run lab.py --offline          # scripted replies: free, no sign-in
uv run lab.py                    # live, with the idempotency key
uv run lab.py --naive            # the refund retry has no key
```

Live runs need `ant auth login` once (see [the labs README](../README.md)). A live run costs about 0.07 US cents on `claude-haiku-5-5`. The HTTP errors are injected by the lab (`FAULTS`), so you see them every run; real 429s and 529s reach the same code.

## Steps

1. Run `uv run lab.py --offline`. Step 1 prints each retry with its wait time. The wait doubles, plus a little random jitter.
2. Find `call_with_retry()`. It retries only `RETRYABLE` status codes and re-raises everything else at once. Note `AsyncAnthropic(max_retries=0)` in `main()`: the SDK's own retries are off because this loop owns them.
3. Find `parse_safely()`. It checks `stop_reason`, parses with `json.loads`, and validates the action and order id. Anything that fails goes to a person instead of crashing the run.
4. Find `RefundService.issue()`. It writes the refund, then "loses" the response the first time. With a key it returns the first result on the retry.
5. Run `uv run lab.py --naive` and read the ledger: two refunds for one order.

## Check yourself

- Why `max_retries=0` on the client? *The SDK retries 429 and 5xx twice by default. With your own four attempts on top, one failure could become twelve requests.*
- Why does `asyncio.gather` not need a `custom_id`? *It returns results in the order of its inputs. Message Batches doesn't, which is why batches need `custom_id`.*

## Change one thing

Set `MAX_IN_FLIGHT = 1` and run it offline. Compare the wall time with the default run. That is the throughput the semaphore trades for staying under your rate limit.

## Files

- `lab.py`: the async fan-out, the retry loop, the safe parser and the payments service.
- `../kit/data/`: the Kestrel tickets and orders.
- `../kit/ccdvf.py`: shared helpers.
