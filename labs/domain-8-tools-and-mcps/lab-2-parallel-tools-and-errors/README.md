# Lab 8.2 · Parallel tool calls, and an error Claude can act on

**Domain 8 · Tools and MCPs · Skill 8.1 Tool Implementation (4.4%)** · Self-practice · about 15 minutes · Model: `claude-haiku-5-5`

A customer asks about three orders at once, and one of the ids doesn't exist. You watch Claude ask for all three lookups in a single turn, run them, send every result back in one message, and turn the bad id into a helpful reply instead of a crash.

## What you will learn

- Parallel tool use: one response can hold several `tool_use` blocks.
- The rule for results: every `tool_use` gets exactly one `tool_result` with the matching `tool_use_id`, and all of them go back together in ONE user message, right after Claude's turn.
- How to report a failure the model can fix: a `tool_result` with `is_error: true` and a message that says what to do next.
- Why the loop stops on `stop_reason`, not on a turn count.

## Files in this folder

| File | What it does |
|---|---|
| `parallel_tools.py` | A small tool loop with one tool, `get_order`, over `labs/data/orders.json`. Prints each turn's `stop_reason`, how many tool calls Claude made at once, each result, the reply and two checks. `--crash` shows the tempting design, where a bad id raises an exception |

## Before you start

Finish the one-time setup in [labs/README.md](../../README.md): `uv` installed, the `.venv` created with the requirements, and your key in `labs/.env`. Then open a terminal in this folder and activate the environment:

```bash
cd labs/domain-8-tools-and-mcps/lab-2-parallel-tools-and-errors
source ../../.venv/bin/activate        # Windows PowerShell: ..\..\.venv\Scripts\Activate.ps1
```

## Steps

1. Open `parallel_tools.py` and find `get_order()`. For a known id it returns the order as JSON; for an unknown id it returns a message plus `True`, meaning "this is an error".

2. Find the `while True:` loop. Each pass sends the conversation, appends Claude's whole turn (`tool_use` blocks included), runs every tool call, and appends one user message holding all the `tool_result` blocks.

3. Run it with `python parallel_tools.py`.

```bash
python parallel_tools.py
```

What you should see: `Turn 1: stop_reason=tool_use, tool_use blocks in this ONE response: 3`, the three results (the third marked `is_error`), `sent 3 tool_result blocks back in one user message`, then `Turn 2: stop_reason=end_turn` and a reply that lists two orders and asks the customer to check the third id. Both checks print `PASS`.

4. Read the reply's line about `K-5099`. Claude repeated the guidance from your error message (check the receipt; ids run from K-5001 to K-5008) because the error said what to do next.

5. Run the tempting design with `python parallel_tools.py --crash`. Now an unknown id raises a `KeyError`.

```bash
python parallel_tools.py --crash
```

What you should see: a `KeyError: 'K-5099'` traceback. The program stops, the customer gets nothing, and the two good lookups are wasted.

6. Find `if turn >= 5: break`. That cap is a runaway guard. The real stop condition is `r.stop_reason != "tool_use"`: Claude says when it's done.

## Run it

```bash
python parallel_tools.py
python parallel_tools.py --crash      # expected to fail with a KeyError
```

## Change one thing

Change the error message in `get_order()` to just `"Error"` and run `python parallel_tools.py` again. Claude still answers, but it can only say something went wrong. It can't tell the customer what to do next. The message in an `is_error` result is an instruction to the model, so write it like one.

## Check yourself

- Claude asks for three tools in one response. How do the results go back? *As three `tool_result` blocks, each with its `tool_use_id`, all in one user message straight after Claude's turn. Splitting them across messages teaches Claude to stop calling tools in parallel.*
- A lookup fails. Raise an exception, or return `is_error`? *Return `is_error: true` with a message that says how to recover. The loop keeps running and Claude can act on the message; an exception ends the run.*

## Exam angle

An original exam-style question for this lab, written for this course from the exam guide. It is not a real exam item. Pick an answer before you read on.

Claude asks for three get_order calls in one response. The developer sends each tool_result back in its own user message, and a mistyped order id raises an exception that ends the run. Claude soon stops calling tools in parallel. What should change?

- **A.** Turn parallel tool use off and handle one order per turn, so each result arrives in a message of its own.
- **B.** Send all three results together in one user message, and return the bad id as an is_error result with a next step.
- **C.** Retry the bad id with nearby ids such as K-5098 and K-5100 until one of them succeeds, then send all the results.
- **D.** Tell Claude in the system prompt to keep calling tools in parallel, and wrap the loop in a try/except that restarts it.

**Answer: B.** Every tool_use needs its tool_result, all in the next user message. An is_error result keeps the loop alive and tells Claude what to say.

Why A fails: Triples the turns and latency to avoid a formatting mistake. Why C fails: Guessing ids can return another customer's order. Why D fails: A prompt can't fix the message format, and a restart repeats the crash.

More practice: the full timed practice exam (53 items, 120 minutes) at https://exams.tertiaryinfotech.com/practice-exams/anthropic/anthropic-ccdv-foundations
