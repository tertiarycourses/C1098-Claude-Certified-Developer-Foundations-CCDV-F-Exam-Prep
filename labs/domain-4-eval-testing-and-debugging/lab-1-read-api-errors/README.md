# Lab 4.1 · Break the request on purpose: read 400, 401 and 404

**Domain 4 · Eval, Testing, and Debugging · Skill 4.1 Debugging and Error Handling (2.6%)** · In class · about 10 minutes · Model: `claude-haiku-5-5`

Every debugging session starts with the status code and the error body. You send five requests with curl, four of them broken in a different way, and learn to read what the API tells you about each one.

## What you will learn

- What a 400, 401 and 404 from the Messages API look like: the status, `error.type` and the message.
- That the API always returns errors in the same JSON shape, with a `request-id` header you can quote to support.
- Which errors mean "your request is wrong": no amount of retrying fixes them.

## Files in this folder

| File | What it does |
|---|---|
| `errors.sh` | Sends five requests with curl (missing field, broken JSON, wrong key, unknown model, then a correct one) and prints the status, error type, message and request-id of each |

## Before you start

Finish the one-time setup in [labs/README.md](../../README.md): `uv` installed, the `.venv` created with the requirements, and your key in `labs/.env`. Then open a terminal in this folder and activate the environment:

```bash
cd labs/domain-4-eval-testing-and-debugging/lab-1-read-api-errors
source ../../.venv/bin/activate        # Windows PowerShell: ..\..\.venv\Scripts\Activate.ps1
```

On Windows, run the `.sh` scripts in Git Bash or WSL. The Python scripts run in any terminal.

## Steps

1. Open `errors.sh` and read the five calls to `send` at the bottom: each comment says what is broken in that request.

2. Run the script with `bash errors.sh`.

```bash
bash errors.sh
```

What you should see: five blocks. Requests 1 and 2 return `400 invalid_request_error`, request 3 returns `401 authentication_error`, request 4 returns `404 not_found_error`, and request 5 returns `200` with the reply `OK`.

3. Read the message under each error. The API names the exact problem: `max_tokens: Field required`, the position of the trailing comma, `invalid x-api-key`, and the model id it could not find.

4. Find the `request-id` line in each block. Every response carries one, errors included: it is the first thing support asks for.

5. Sort the four errors into two groups: "the request is wrong" (400, 404) and "the credential is wrong" (401). None of them is fixed by sending the same request again.

## Run it

```bash
bash errors.sh
```

## Change one thing

In request 4, change the model back to `claude-haiku-5-5` and run `bash errors.sh` again. The 404 becomes a 200. A one-character typo in a model id is a config bug: it fails the same way every time, so the fix is in your settings, not in a retry loop.

## Check yourself

- A request returns 400 with `max_tokens: Field required`. Should your code retry it? *No. The same body fails the same way every time. Fix the request.*
- What does every error response carry that you should log? *The `request-id` header (and the HTTP status and `error.type`), so you can trace the call and quote it to support.*

## Exam angle

An original exam-style question for this lab, written for this course from the exam guide. It is not a real exam item. Pick an answer before you read on.

After a deploy, every call from Kestrel's ticket summariser returns HTTP 400 with error.type invalid_request_error and the message 'max_tokens: Field required'. On-call wants the failures to stop fast. What should they do?

- **A.** Raise max_retries to 5, so the SDK keeps trying until the API accepts the request again.
- **B.** Fix the request: the deploy dropped max_tokens, so restore it and redeploy.
- **C.** Switch to a larger model, because the current one is rejecting the summariser's longer requests.
- **D.** Open a support case and wait, because a 400 means the API is having trouble on its side.

**Answer: B.** A 400 means the request itself is wrong, and the message names the missing field. The same body fails every time, so the fix is in the code.

Why A fails: Retries resend the same invalid body, fail the same way and add load. Why C fails: A different model doesn't add the missing field; the request stays invalid. Why D fails: 4xx errors are client-side. A problem on the API's side shows as 5xx or 529.

More practice: the full timed practice exam (53 items, 120 minutes) at https://exams.tertiaryinfotech.com/practice-exams/anthropic/anthropic-ccdv-foundations
