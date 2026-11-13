# Lab 1.1 · Your first call to Claude: curl, then Python

**Domain 1 · Agents and Workflows · Skill 1.1 Agent Architecture (4.5%)** · In class · about 15 minutes · Model: `claude-haiku-5-5`

Every agent and workflow in this course is built from one thing: a single call to the Messages API. You send it twice, first by hand with curl, then with the Python SDK, and read every field that comes back.

## What you will learn

- The three headers and the request body the Messages API expects.
- How to read a response: content blocks, `stop_reason`, `usage` and the ids.
- Why you read the text block instead of `content[0]`: Claude Haiku 5.5 may think first, so the first block can be a `thinking` block.
- How the SDK finds your key in the environment, so the key never appears in your code.

## Files in this folder

| File | What it does |
|---|---|
| `request.json` | The request body: model, max_tokens, system prompt and one user message |
| `call.sh` | Sends `request.json` with curl, saves the headers and body in `out/`, and prints the fields that matter |
| `first_call.py` | Sends the same request with the Python SDK and prints each field of the response, plus the cost |

## Before you start

Finish the one-time setup in [labs/README.md](../../README.md): `uv` installed, the `.venv` created with the requirements, and your key in `labs/.env`. Then open a terminal in this folder and activate the environment:

```bash
cd labs/domain-1-agents-and-workflows/lab-1-first-api-call
source ../../.venv/bin/activate        # Windows PowerShell: ..\..\.venv\Scripts\Activate.ps1
```

On Windows, run the `.sh` scripts in Git Bash or WSL. The Python scripts run in any terminal.

## Steps

1. Open `request.json` and find the four parts of the body: `model`, `max_tokens`, `system` and `messages`. Only `system` is optional.

2. Run the curl script with `bash call.sh`. It sends three headers: your key (`x-api-key`), the API version (`anthropic-version`) and the content type.

```bash
bash call.sh
```

What you should see: `HTTP status: 200`, a `request-id`, then the content types (`thinking`, `text`), the reply, `stop_reason: end_turn` and the token counts.

3. Open `out/response.json`. Find the `thinking` block (its text is empty: Haiku 5.5 hides its thinking by default) and the `text` block that holds the reply. Find `usage`: that is what you are billed for.

4. Run the Python version with `python first_call.py`. It sends the same request through the SDK.

```bash
python first_call.py
```

What you should see: the same fields, plus the request id and the cost of the call (about US$0.0001).

5. Open `first_call.py` and find `anthropic.Anthropic()`. There is no key in the code: `load_dotenv()` copies it from `labs/.env` into the environment, and the SDK reads `ANTHROPIC_API_KEY` from there.

6. Find the line that prints the reply. It joins the blocks whose `type` is `text`. Code that reads `response.content[0].text` breaks here, because block 0 is a `thinking` block.

## Run it

```bash
bash call.sh
python first_call.py
```

## Change one thing

In `request.json`, set `"max_tokens": 40` and run `bash call.sh` again. The reply is cut off and `stop_reason` becomes `max_tokens`: Claude didn't finish, your cap stopped it. Code that ignores `stop_reason` would treat that half-answer as complete. Set it back to 1024.

## Check yourself

- What tells you that Claude finished on its own? *`stop_reason` is `end_turn`. `max_tokens` means your cap cut the reply off.*
- Where does the SDK get the key, and why does that matter? *From the `ANTHROPIC_API_KEY` environment variable. The key stays in `.env`, which is git-ignored, so it never lands in your code or your repository.*

## Exam angle

An original exam-style question for this lab, written for this course from the exam guide. It is not a real exam item. Pick an answer before you read on.

Kestrel wants each email about shipping times answered with a one-paragraph draft. Every reply follows the same pattern and needs no lookups. The team is choosing an architecture. What should it build first?

- **A.** An agent loop with a shipping-lookup tool, so the design is already in place if lookups are needed later.
- **B.** One Messages API call per email, with the shipping policy in the system prompt.
- **C.** A supervisor agent that passes each email to a writer subagent and then to a reviewer subagent.
- **D.** A Claude Agent SDK application with file and web tools, so the agent can research each email itself.

**Answer: B.** One known step and no lookups: a single call is the simplest design that works. An agent adds cost, latency and failure modes the task never needs.

Why A fails: Builds for a need that doesn't exist; the tool loop adds turns and cost to every email. Why C fails: Two extra calls per email to coordinate work that one call already does. Why D fails: Gives broad tools to a task that needs none, which raises cost and risk.

More practice: the full timed practice exam (53 items, 120 minutes) at https://exams.tertiaryinfotech.com/practice-exams/anthropic/anthropic-ccdv-foundations
