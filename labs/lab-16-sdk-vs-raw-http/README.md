# Lab 16 · SDK vs raw HTTP

**Domain 5 · Model Selection and Optimization · Skill: Technical Fundamentals (6.1%)** · Self-study · about 15 minutes

You send one Kestrel question twice: by hand over HTTPS with `httpx`, and through the Anthropic Python SDK. Then you do the same for an error and for a streamed reply, and list what the SDK did for you.

## The exam question

A Kestrel developer calls the Messages API from Python with hand-written HTTP. Their wrapper retries every non-200 response five times, and parses streamed replies by splitting the body on newlines. They report stream-parsing bugs, and extra load on the API whenever it is busy. What do you recommend?

- **A.** Switch the streaming call to a WebSocket connection, so each message arrives whole and the code no longer splits on newlines.
- **B.** Raise the retry count to 10 for every non-200 response, so each request keeps trying until the busy period has passed.
- **C.** Use the Python SDK: typed errors, built-in retries with backoff for 429 and 5xx, and stream helpers; tune `max_retries`.
- **D.** Turn streaming off and wait for each whole response, so the code parses one complete body and never has to split a stream.

**Answer: C.** The SDK wraps the same REST endpoint and already does what this code gets wrong: it retries only what can succeed, with backoff, and parses Server-Sent Events.

Why A fails: Messages streaming is SSE over HTTP, not WebSockets. Why B fails: Adds load during the same outage and still retries 400s. Why D fails: Gives up streaming and its fast first words, and still retries every non-200 response.

## What you will see

| | |
|---|---|
| Tempting design | Hand-written HTTP in a language that has an SDK, plus your own retries and SSE parser. |
| Right design | The SDK's client, typed exceptions, default retries and `messages.stream()`. |
| Evidence | The same answer both ways, a 404 as a status code (raw) vs `NotFoundError` (SDK), raw SSE event counts (`message_start` ... `message_stop`, including `ping`), and the SDK's `max_retries`. |

## Run it

From this folder:

```bash
uv run lab.py --offline          # httpx MockTransport + scripted SDK: free, no sign-in
uv run lab.py                    # live: 3 raw calls and 3 SDK calls
```

Live runs need `ant auth login` once (see [the labs README](../README.md)). If `ANTHROPIC_API_KEY` is set, the raw calls send it as `x-api-key`. Otherwise they get a short-lived token with `ant auth print-credentials --access-token` and send it as `Authorization: Bearer`, plus `anthropic-beta: oauth-2025-04-20`. The token is never printed. A live run costs about 0.03 US cents on `claude-haiku-5-5`.

## Steps

1. Run `uv run lab.py --offline`. The raw calls go to an `httpx.MockTransport` that answers like the API, so the parsing code is the same code that runs live.
2. Read `auth_headers()` and the `headers` dict in `lab.py`. That is work the SDK does for you: credentials and the `anthropic-version` header.
3. Run it live. In step 2, the raw 404 does not raise anything: your code must read the status and the JSON error body.
4. In step 3, look at the event names. The raw parser has to track `event:` lines, decode each `data:` line and pick out `text_delta`. Live runs also send `ping` events, which a careless parser can trip on.
5. Read the closing table. Each row is code you would own if you skipped the SDK.

## Check yourself

- Does Messages API streaming use WebSockets? *No. It uses Server-Sent Events over one HTTP response. Local MCP servers use stdio; remote MCP servers use Streamable HTTP.*
- A colleague wraps every SDK call in their own five-try retry loop. What happens on a 529? *Each of their tries makes up to three SDK attempts, so one request can become fifteen. Set `max_retries` on the client instead.*

## Change one thing

In step 2, replace `"model": "claude-nope-9-9"` with `"messages": []` in the raw request. Rerun live. You get a 400 `invalid_request_error` body to parse (and the 404 check fails, as it should); the SDK would raise `BadRequestError`. Same endpoint, different amount of your own code.

## Files

- `lab.py`: raw `httpx` calls, the SSE parser, the SDK calls and the comparison.
- `../kit/ccdvf.py`: shared helpers (sign-in, offline replies, checks).
- `../kit/data/policy.md`: the policy the question is about.
