# Lab 1.3 · One tool call by hand: tool_use out, tool_result back

**Domain 1 · Agents and Workflows · Skill 1.2 Agent Construction with Claude (5.3%)** · In class · about 10 minutes · Model: `claude-haiku-5-5`

Claude can't look anything up by itself. You describe a tool, Claude asks you to run it, your code runs it, and you send the result back. You do one round trip by hand, first with curl and then with Python.

## What you will learn

- How a tool is defined: `name`, `description` and `input_schema`.
- What `stop_reason: "tool_use"` means: Claude is waiting for your code.
- How to send a `tool_result` that answers the `tool_use` block by its id.
- Why the history must keep Claude's `tool_use` turn before your result.

## Files in this folder

| File | What it does |
|---|---|
| `request.json` | A request that defines the `get_order` tool and asks about order K-5004 |
| `tool_call.sh` | Sends `request.json` with curl and prints the `tool_use` block Claude returns |
| `tool_call.py` | Does the full round trip: call 1, runs `get_order` on `labs/data/orders.json`, call 2 with the `tool_result` |

## Before you start

Finish the one-time setup in [labs/README.md](../../README.md). Then open a terminal in this folder and activate the environment:

```bash
cd labs/domain-1-agents-and-workflows/lab-3-first-tool-call
source ../../.venv/bin/activate        # Windows PowerShell: ..\..\.venv\Scripts\Activate.ps1
```

On Windows, run the `.sh` scripts in Git Bash or WSL.

## Steps

1. Open `request.json` and find the `tools` list. The `description` tells Claude when to use `get_order`; `input_schema` says what to pass.

2. Send it with curl: `bash tool_call.sh`.

```bash
bash tool_call.sh
```

What you should see: `stop_reason: tool_use` and a `tool_use` block with an `id`, the name `get_order` and the input `{"order_id": "K-5004"}`. There is no answer yet: Claude is waiting.

3. Run the full round trip in Python: `python tool_call.py`.

```bash
python tool_call.py
```

What you should see: call 1 ends with `tool_use`, your code prints the order record, and call 2 ends with `end_turn` and an answer saying the poles are still in transit.

4. In `tool_call.py`, find the two `messages.append` lines. The first keeps Claude's `tool_use` turn. The second sends every `tool_result` in one user message, each matched by `tool_use_id`.

5. Ask about an order that doesn't exist: `python tool_call.py --question "Where is order K-9999?"`.

```bash
python tool_call.py --question "Where is order K-9999?"
```

What you should see: the tool returns "No order K-9999", and Claude asks the customer to check the id instead of inventing a status.

## Run it

```bash
bash tool_call.sh
python tool_call.py
python tool_call.py --question "What did I pay for order K-5003?"
```

## Change one thing

In `tool_call.py`, comment out the line `messages.append({"role": "assistant", "content": r1.content})` and run again. Call 2 returns a 400 error: a `tool_result` must answer a `tool_use` that is in the history. Put the line back.

## Check yourself

- Who runs the tool: Claude or your code? *Your code. Claude only returns a `tool_use` block saying which tool to run and with what input.*
- How does Claude know which result belongs to which request? *Each `tool_result` carries the `tool_use_id` of the block it answers.*

## Exam angle

An original exam-style question for this lab, written for this course from the exam guide. It is not a real exam item. Pick an answer before you read on.

Claude replies to a Kestrel request with stop_reason "tool_use" and a get_order block for order K-5004. Your code fetches the order. What must the next request contain so Claude can finish the answer?

- **A.** The history so far, Claude's tool_use turn, then a user message with a tool_result carrying the same tool_use_id.
- **B.** Only a new user message that pastes the order record as text, since Claude keeps the earlier turns on the server.
- **C.** An assistant message holding the order record, so Claude continues from a prefilled turn that already has the data.
- **D.** The original request again with tool_choice set to get_order, so Claude calls the tool a second time and reads it.

**Answer: A.** The API is stateless: resend the history, keep Claude's tool_use turn, and answer it with a tool_result whose tool_use_id matches.

Why B fails: The API keeps no conversation state between requests, and the tool_use turn would be missing. Why C fails: Assistant prefill returns a 400 on Haiku 5.5, and a tool's output belongs in a tool_result. Why D fails: Claude never runs tools itself; your code does, so asking again just repeats the request.

More practice: the full timed practice exam (53 items, 120 minutes) at https://exams.tertiaryinfotech.com/practice-exams/anthropic/anthropic-ccdv-foundations
