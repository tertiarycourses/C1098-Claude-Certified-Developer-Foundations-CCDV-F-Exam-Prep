# Lab 5.3 · The same call by hand and through the SDK

**Domain 5 · Model Selection and Optimization · Skill 5.2 Technical Fundamentals (6.1%)** · Self-practice · about 10 minutes · Model: `claude-haiku-5-5`

The SDK is a wrapper around one REST endpoint. You send the same request with curl and through the SDK, read the response headers both ways, and list what the SDK does for you that a hand-written HTTP call does not.

## What you will learn

- Where the `request-id` and the `anthropic-ratelimit-*` headers live, and what they tell you.
- How to reach the raw HTTP response from the SDK with `messages.with_raw_response`.
- What the SDK adds: retries with backoff, a timeout, typed errors and stream parsing.

## Files in this folder

| File | What it does |
|---|---|
| `raw_headers.sh` | Sends one request with curl, saves the headers and body in `out/`, and prints the status, request-id, rate-limit headers and reply |
| `sdk_raw.py` | Sends the same request with `messages.with_raw_response.create()`, prints the same headers, parses the typed `Message`, and lists the SDK's defaults |

## Before you start

Finish the one-time setup in [labs/README.md](../../README.md): `uv` installed, the `.venv` created with the requirements, and your key in `labs/.env`. Then open a terminal in this folder and activate the environment:

```bash
cd labs/domain-5-model-selection-and-optimization/lab-3-raw-http-vs-sdk
source ../../.venv/bin/activate        # Windows PowerShell: ..\..\.venv\Scripts\Activate.ps1
```

On Windows, run the `.sh` scripts in Git Bash or WSL. The Python scripts run in any terminal.

## Steps

1. Run the curl version with `bash raw_headers.sh`.

```bash
bash raw_headers.sh
```

What you should see: `HTTP status: 200`, a `request-id`, the `anthropic-ratelimit-*` headers (limits, what remains, and when each resets) and a one-sentence reply.

2. Read the rate-limit headers. `requests-remaining` dropped by one; the token limits show how much your organisation can send per minute.

3. Run the SDK version with `python sdk_raw.py`.

```bash
python sdk_raw.py
```

What you should see: the same status and headers, then the reply from the parsed `Message`, then the SDK's defaults: 2 retries, a 10-minute read timeout, typed errors and a stream helper.

4. Open `sdk_raw.py` and find `raw.parse()`. It turns the raw response into the same typed object `messages.create()` returns, so you get headers and fields from one call.

5. Compare the two scripts. The curl version sets the version header, saves files and parses JSON by hand; the SDK does all of that, and retries a 429 or 529 for you.

## Run it

```bash
bash raw_headers.sh
python sdk_raw.py
```

## Change one thing

In `sdk_raw.py`, create the client with `anthropic.Anthropic(max_retries=5, timeout=30.0)` and run `python sdk_raw.py` again. The defaults it prints change. Tune these two on the client instead of writing your own retry loop.

## Check yourself

- A teammate calls the API with hand-written HTTP from Python and retries every non-200 five times. What do you suggest? *Use the SDK: it retries only what can recover (429, 5xx, connection errors) with backoff, and raises typed errors for the rest.*
- Where do you find how close you are to a rate limit? *The `anthropic-ratelimit-*` response headers; with the SDK, through `messages.with_raw_response`.*

## Exam angle

An original exam-style question for this lab, written for this course from the exam guide. It is not a real exam item. Pick an answer before you read on.

A Kestrel developer calls the Messages API from Python with hand-written HTTP, retries every non-200 response five times, and splits streamed replies on newlines. They report stream-parsing bugs and extra load when the API is busy. What do you recommend?

- **A.** Switch the streaming call to a WebSocket connection, so each message arrives whole and the code no longer splits on newlines.
- **B.** Raise the retry count to 10 for every non-200 response, so each request keeps trying until the busy period has passed.
- **C.** Turn streaming off and wait for each whole response, so the code parses one complete body and never has to split a stream.
- **D.** Use the Python SDK: typed errors, built-in retries with backoff for 429 and 5xx, and stream helpers; tune max_retries.

**Answer: D.** The SDK wraps the same endpoint and does what this code gets wrong: it retries only what can succeed, with backoff, and parses server-sent events.

Why A fails: Messages streaming is server-sent events over HTTP, not WebSockets. Why B fails: Adds load during the same busy period and still retries 400s. Why C fails: Gives up streaming and its fast first words, and still retries every non-200 response.

More practice: the full timed practice exam (53 items, 120 minutes) at https://exams.tertiaryinfotech.com/practice-exams/anthropic/anthropic-ccdv-foundations
