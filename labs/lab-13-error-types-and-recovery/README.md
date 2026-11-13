# Lab 13 · Error types and recovery

**Domain 4 · Eval, Testing, and Debugging · Skill: Debugging and Error Handling (2.6%)** · In class · about 15 minutes

You inject thirteen kinds of failure into the Kestrel support desk, name each one, and pick the recovery that can actually work: retry with backoff, fix the request, re-auth, continue, or stop.

## The exam question

Kestrel's ticket summariser wraps every API call in a loop that retries any exception five times. After a deploy, a typo in the model id makes every request fail, and the logs show five attempts per ticket and a growing queue. Separately, some summaries end mid-sentence on HTTP 200. Which change fixes both problems?

- **A.** Raise the retry count to 10 with longer exponential backoff, so every request has more time to succeed once the API recovers.
- **B.** Retry 429, 500, 529 and timeouts with backoff, fail fast on 400 and 404, and continue a reply that stopped on `max_tokens`.
- **C.** Move the summariser to a larger model, which fails less often and writes complete summaries instead of stopping mid-sentence.
- **D.** Catch every exception and return an empty summary, so one bad request never blocks the queue and gaps can be reviewed later.

**Answer: B.** A 404 fails the same way every time, so retries only add load. The cut-off summaries are HTTP 200 with `stop_reason` `max_tokens`: they need more room or a continuation, not a retry.

Why A fails: Retries the 404 even more and still ignores `stop_reason`. Why C fails: Changes neither cause: a bad model id and a token budget. Why D fails: Hides both failures from the people who must fix them.

## What you will see

| | |
|---|---|
| Tempting design | `--naive`: retry every exception up to 4 times and treat any HTTP 200 as success. |
| Right design | Classify by status and `stop_reason`, then apply one of five recoveries. |
| Evidence | Five failures provoked live (404, 400, 401, a timeout, `max_tokens`) and eight simulated (403, 413, 429 with and without `retry-after`, 500, 529, `pause_turn`, `refusal`), each with its recovery, attempt count and outcome. |

## Run it

From this folder:

```bash
uv run lab.py --offline          # scripted replies: free, no sign-in
uv run lab.py                    # live: real 404, 400, 401, timeout and max_tokens
uv run lab.py --naive            # live, retry everything, trust any 200
```

Live runs need `ant auth login` once (see [the labs README](../README.md)). A live run costs about 0.03 US cents on `claude-haiku-5-5`: the errors themselves are not billed.

## Steps

1. Run `uv run lab.py --offline`. Read the table: the failure seen first, the recovery chosen, how many attempts it took, and the outcome.
2. Open `lab.py` and read `classify_error()`. It decides from the exception's class and `status_code`, never from the message text. Note the 429 split: with `retry-after` it is a rate limit, without it it is likely a spend cap and retrying can't help.
3. Read `classify_response()`. HTTP 200 still needs handling: `max_tokens` and `pause_turn` mean continue, `refusal` means stop.
4. Run it live: `uv run lab.py`. The first five rows are real API responses. Note the request ids printed on the errors: that is what you give support.
5. Run `uv run lab.py --naive`. Count the attempts thrown at errors that will never succeed, and notice the cut-off answer delivered as a success.

## Check yourself

- Why does the lab turn off the SDK's retries with `max_retries=0`? *So you can see every attempt. In production keep them: the SDK already retries connection errors, 408, 409, 429 and 5xx twice with backoff. Adding your own loop on top multiplies attempts.*
- A request returns 429 with no `retry-after` header, again and again. What do you suspect? *A spend or usage cap, not a short-term rate limit. Stop, report it, and check your limits.*

## Change one thing

In `cases`, change the "answer cut off" request from `max_tokens: 16` to `max_tokens: 4000` and rerun live. The row now reads `none needed` after one attempt, and its check fails on purpose: the cut-off was a budget you set, not a fault in the model.

## Files

- `lab.py`: the classifier, the recovery runner and the thirteen injected failures.
- `../kit/ccdvf.py`: shared helpers (sign-in, offline replies, cost, checks).
- `../kit/data/policy.md`: the Kestrel support policy the live requests ask about.
