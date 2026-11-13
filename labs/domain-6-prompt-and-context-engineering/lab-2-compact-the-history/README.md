# Lab 6.2 · Keep the case facts, drop the bulky records

**Domain 6 · Prompt and Context Engineering · Skill 6.1 Context Engineering (3.8%)** · Self-practice · about 15 minutes · Model: `claude-haiku-5-5`

A long support chat resends its whole history on every turn. You build the same 10-lookup chat three ways (raw 40-field records, records pruned to 7 fields, and old turns compacted into a case-facts block), count the tokens of each for free, then check that the compacted version still answers correctly.

## What you will learn

- Why every turn costs more than the last: the API is stateless, so the whole history is sent each time.
- Pruning: trim tool results to the fields answers need as they enter history.
- Compaction: replace old turns with a short facts block that code writes, so ids and amounts are copied exactly.
- How to measure context size for free with `count_tokens` before you pay for a call.

## Files in this folder

| File | What it does |
|---|---|
| `compact.py` | Builds the raw, pruned and compacted histories, counts their tokens, and asks the final question on the compacted one |

## Before you start

Finish the one-time setup in [labs/README.md](../../README.md): `uv` installed, the `.venv` created with the requirements, and your key in `labs/.env`. Then open a terminal in this folder and activate the environment:

```bash
cd labs/domain-6-prompt-and-context-engineering/lab-2-compact-the-history
source ../../.venv/bin/activate        # Windows PowerShell: ..\..\.venv\Scripts\Activate.ps1
```

## Steps

1. Open `compact.py` and find `bulky()`. It adds 33 warehouse fields to each order, the way a real order system returns far more than any answer needs.

2. Run the script with `python compact.py`.

```bash
python compact.py
```

What you should see: about 10,700 input tokens for the raw history, under 1,000 pruned, about 200 compacted, then an answer that still names K-5003 and SGD 649 with two PASS checks.

3. Find `KEEP`, the seven fields the pruned history keeps. Pruning happens when the record enters history, before it is ever resent.

4. Find `compacted()`. The `<case_facts>` block is written by code, not by Claude, so the order id and amount are copied exactly and can't be rounded or dropped by a summary.

5. Read the last line: at 1,000 turns the raw history costs about fifty times more in input alone, and the noise makes later answers worse.

## Run it

```bash
python compact.py
```

## Change one thing

In `compacted()`, change `SGD 649.00` to `about SGD 600` and run it again. The answer now repeats the wrong amount. This is what a free-text summary can do to the one number that matters. Change it back.

## Check yourself

- Is a 1M-token context window a fix for a long, noisy history? *No. Everything still gets resent and billed on every turn, and the noise still hurts answers. Prune and compact.*
- Why should code, not Claude, write the facts that compaction keeps? *Code copies ids and amounts exactly. A model's summary can round, merge or drop them.*

## Exam angle

An original exam-style question for this lab, written for this course from the exam guide. It is not a real exam item. Pick an answer before you read on.

A Kestrel support chat runs for 40 turns. Each order lookup returns a 40-field record, and every record stays in history. Cost per turn keeps rising and late answers mix up orders. What change best fixes both problems?

- **A.** Switch to a model with a 1M-token context window, so all 40 records fit with room to spare and nothing has to be removed.
- **B.** Trim each record to the needed fields as it enters history; compact old turns into a facts block with ids and amounts copied exactly.
- **C.** Add a system prompt line telling Claude to ignore the record fields it doesn't need, and to double-check every order id it uses.
- **D.** Every ten turns, have Claude write a one-paragraph summary of the chat so far, replace the history with it, and drop the rest.

**Answer: B.** Pruning removes the bulk at the source, and compaction shortens old history while code keeps the exact ids and amounts later answers need.

Why A fails: Every turn still resends the noise, so cost keeps climbing and quality still drops. Why C fails: The fields are still in context and still billed; a prompt can't remove tokens. Why D fails: A free-text summary can drop or round the very ids and amounts that matter later.

More practice: the full timed practice exam (53 items, 120 minutes) at https://exams.tertiaryinfotech.com/practice-exams/anthropic/anthropic-ccdv-foundations
