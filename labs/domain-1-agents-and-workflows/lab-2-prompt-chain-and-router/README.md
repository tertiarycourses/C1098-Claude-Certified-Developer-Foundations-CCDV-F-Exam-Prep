# Lab 1.2 · A workflow: route the ticket, then draft the reply

**Domain 1 · Agents and Workflows · Skill 1.1 Agent Architecture (4.5%)** · In class · about 10 minutes · Model: `claude-haiku-5-5`

Most support tickets follow steps you can write down in advance, so they need a workflow, not an agent. You build one: a cheap call labels each ticket, your code sends each label down a fixed path, and only the open-ended tickets get a second call.

## What you will learn

- The routing pattern: one cheap classification call, then code picks the path.
- Prompt chaining with a gate: code checks the output of step 1 before step 2 runs.
- Why `output_config={"effort": "low"}` suits a simple labelling call.
- How to count calls, tokens and cost for a whole batch of tickets.

## Files in this folder

| File | What it does |
|---|---|
| `route_and_draft.py` | Labels each of the 12 Kestrel tickets, rejects any label outside the fixed set, routes the rest, and drafts replies only for `investigate` tickets |

The tickets come from `labs/data/tickets.jsonl`.

## Before you start

Finish the one-time setup in [labs/README.md](../../README.md). Then open a terminal in this folder and activate the environment:

```bash
cd labs/domain-1-agents-and-workflows/lab-2-prompt-chain-and-router
source ../../.venv/bin/activate        # Windows PowerShell: ..\..\.venv\Scripts\Activate.ps1
```

## Steps

1. Open `route_and_draft.py` and find `LABELS` and `PATHS`: the fixed set of labels and the fixed path your code takes for each one.

2. Find `classify()`. It asks Claude for exactly one label, with `effort` set to `low` because labelling needs little thinking.

3. Run the workflow on all 12 tickets with `python route_and_draft.py`.

```bash
python route_and_draft.py
```

What you should see: one line per ticket with its label and path, a short draft under each `investigate` ticket, and a total of about 14 calls costing well under a tenth of a US cent.

4. Find the gate: `if label not in LABELS`. If Claude ever replies with anything else, the ticket goes to a person and never reaches step 2.

5. Count the drafting calls. Only the tickets whose next step can't be written down (such as T-202, a parcel marked delivered but not received) reach `draft()`.

6. Run one ticket on its own with `python route_and_draft.py --ticket T-206`.

```bash
python route_and_draft.py --ticket T-206
```

What you should see: T-206 labelled `refund_or_replacement` and sent down the fixed refund path, with one call.

## Run it

```bash
python route_and_draft.py
python route_and_draft.py --ticket T-206
```

## Change one thing

Remove `"product_question"` from `LABELS` and run again. Tickets T-207 and T-212 now get some other label, or hit the gate and go to a person. Your code, not the model, decides what a label is allowed to be. Put the label back afterwards.

## Check yourself

- In this workflow, who decides the next step: Claude or your code? *Your code. Claude only fills in the label; `PATHS` fixes what happens next. That is what makes it a workflow.*
- Why run the labelling call at low effort? *It is a simple, high-volume step. Low effort keeps thinking tokens, cost and latency down.*

## Exam angle

An original exam-style question for this lab, written for this course from the exam guide. It is not a real exam item. Pick an answer before you read on.

Kestrel's support desk gets 12 ticket types. Nine follow fixed steps (order status, shipping times, size exchange). Three need open-ended investigation. The team plans to send every ticket through one autonomous agent. What design best balances cost, auditability and capability?

- **A.** Send all 12 types through one agent loop with a detailed system prompt per type, so a single design handles every ticket.
- **B.** Write a hard-coded decision tree for all 12 types, with extra branches for the three open-ended ones, so every path is auditable.
- **C.** Keep the single agent but run it at the highest effort setting, so it makes fewer mistakes on the routine tickets.
- **D.** Classify each ticket with one cheap call, run fixed workflows for the nine known types, and send the other three to the agent.

**Answer: D.** Routing: a cheap classifier sends known ticket types down fixed, auditable paths, and agent cost is spent only where the path can't be written down.

Why A fails: Pays agent cost and latency on tickets whose steps are known, and loses a fixed audit trail. Why B fails: Breaks on the open-ended tickets, where the next step depends on what is found. Why C fails: Raises cost on every ticket and does not change the architecture problem.

More practice: the full timed practice exam (53 items, 120 minutes) at https://exams.tertiaryinfotech.com/practice-exams/anthropic/anthropic-ccdv-foundations
