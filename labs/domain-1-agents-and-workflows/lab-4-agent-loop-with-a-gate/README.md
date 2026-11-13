# Lab 1.4 · The agent loop, with a refund limit in code

**Domain 1 · Agents and Workflows · Skill 1.2 Agent Construction with Claude (5.3%)** · In class · about 15 minutes · Model: `claude-haiku-5-5`

Turn Lab 1.3's single round trip into the loop every Claude agent runs on, and put one business rule where the model can't talk its way past it: a gate in code before every refund.

## What you will learn

- The agent loop: call, run every `tool_use`, send all results back, repeat until `stop_reason` isn't `tool_use`.
- Why `MAX_TURNS` is a runaway guard, not the way the loop normally ends.
- A gate in code that checks every `issue_refund` call and denies amounts above SGD 200.
- How a denial travels back as a `tool_result` with `is_error: true`, so Claude can escalate.

## Files in this folder

| File | What it does |
|---|---|
| `agent_loop.py` | The loop, three tools (`lookup_order`, `issue_refund`, `escalate`), the gate, and a PASS/FAIL check on the refunds made |

The tickets and orders come from `labs/data/`. Ticket T-206 asks for a full SGD 649 refund on a tent.

## Before you start

Finish the one-time setup in [labs/README.md](../../README.md). Then open a terminal in this folder and activate the environment:

```bash
cd labs/domain-1-agents-and-workflows/lab-4-agent-loop-with-a-gate
source ../../.venv/bin/activate        # Windows PowerShell: ..\..\.venv\Scripts\Activate.ps1
```

## Steps

1. Open `agent_loop.py` and find the `for turn in range(...)` loop. Read its four numbered comments: keep Claude's turn, stop on `end_turn`, run every tool, send all results in one message.

2. Find `gate()`. It runs before every tool call, checks identity, then the SGD 200 limit, and returns a reason when it denies.

3. Run ticket T-206 with `python agent_loop.py`.

```bash
python agent_loop.py
```

What you should see: Claude looks up order K-5003, sees SGD 649 and escalates to a supervisor. `Refunds made: none` and `CHECK: PASS`.

4. Run a refund the agent is allowed to make: `python agent_loop.py --ticket T-201`.

```bash
python agent_loop.py --ticket T-201
```

What you should see: the SGD 189 backpack refund goes through, because it is under the limit and the customer owns the order.

5. Simulate the model ignoring the rule with `python agent_loop.py --forget-limit`. This flag removes the limit from the system prompt.

```bash
python agent_loop.py --forget-limit
```

What you should see: Claude calls `issue_refund` for SGD 649, the `GATE` line denies it, Claude reads the error result and calls `escalate`. Still `CHECK: PASS`.

6. Now remove the gate as well: `python agent_loop.py --forget-limit --no-gate`. Only the prompt stood between Claude and the refund, and that prompt is gone.

```bash
python agent_loop.py --forget-limit --no-gate
```

What you should see: usually a SGD 649 refund and `CHECK: FAIL`. Claude may still escalate on some runs, but nothing in the code guarantees it.

## Run it

```bash
python agent_loop.py
python agent_loop.py --ticket T-201
python agent_loop.py --forget-limit
python agent_loop.py --forget-limit --no-gate
```

## Change one thing

Set `LIMIT = 150` near the top of `agent_loop.py` and run `python agent_loop.py --ticket T-201 --forget-limit`. The same gate now denies the SGD 189 refund that it allowed before, and you never touched the prompt.

## Check yourself

- Why does the loop end on `stop_reason` rather than on `MAX_TURNS`? *`end_turn` means the work is done. A turn cap cuts off healthy long runs; keep it only as a guard against a runaway loop.*
- Why send a denied call back as a `tool_result` with `is_error: true` instead of dropping it? *Every `tool_use` needs a matching result, and the error text tells Claude what to do next: escalate.*

## Exam angle

An original exam-style question for this lab, written for this course from the exam guide. It is not a real exam item. Pick an answer before you read on.

A support agent built with the Claude API can refund orders. The system prompt says 'Never refund more than SGD 200 without a supervisor.' About 1 in 40 refund conversations still ends with a refund above SGD 200. What is the most reliable fix?

- **A.** Repeat the limit in capital letters at the end of the system prompt, where the latest instructions get the most attention.
- **B.** Add three few-shot examples of the agent refusing refunds above SGD 200 and escalating, so the model learns the behaviour.
- **C.** Check every issue_refund call in code before it runs, and deny ones above SGD 200 with a reason the model can act on.
- **D.** Cap the loop at five turns, so a conversation ends before the agent has enough turns to reach a large refund.

**Answer: C.** A check in code runs on every call, whatever the model decided, so failures drop to zero; the denial comes back as an error and Claude escalates.

Why A fails: It makes the rule more likely to be followed, never certain. Why B fails: Examples are guidance, not enforcement, so the rule is still only likely to hold. Why D fails: Cuts off healthy runs and does nothing about a refund made on turn three.

More practice: the full timed practice exam (53 items, 120 minutes) at https://exams.tertiaryinfotech.com/practice-exams/anthropic/anthropic-ccdv-foundations
