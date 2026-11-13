# Lab 5.6 · A spend cap the loop cannot cross

**Domain 5 · Model Selection and Optimization · Skill 5.4 Cost and Token Management (2.8%)** · Self-practice · about 10 minutes · Model: `claude-haiku-5-5`

A loop that runs all night with no limit is how a surprise bill happens. You give a reply-drafting loop a budget and make it check the worst case before every call, so it stops before it can overspend, not after.

## What you will learn

- How to price a call before sending it: `count_tokens` for the input, `max_tokens` as the most output it can bill.
- Why the check belongs before the call: afterwards, the money is already spent.
- That `max_tokens` is a cost ceiling per call, and a workspace spend limit in the Console is the outer guard.

## Files in this folder

| File | What it does |
|---|---|
| `budget_guard.py` | Drafts replies to the 12 tickets, checks the worst-case cost of each call against the remaining budget first, and stops before a call that could cross the cap; `--cap` sets the budget |

## Before you start

Finish the one-time setup in [labs/README.md](../../README.md): `uv` installed, the `.venv` created with the requirements, and your key in `labs/.env`. Then open a terminal in this folder and activate the environment:

```bash
cd labs/domain-5-model-selection-and-optimization/lab-6-budget-guard
source ../../.venv/bin/activate        # Windows PowerShell: ..\..\.venv\Scripts\Activate.ps1
```

## Steps

1. Open `budget_guard.py` and find the `worst = ...` line: counted input tokens at the input price, plus `MAX_TOKENS` at the output price.

2. Run it with the default cap using `python budget_guard.py`.

```bash
python budget_guard.py
```

What you should see: a few tickets marked `sent`, then a `STOP` line, and "Drafted N of 12 tickets". The total never passes US$0.0008.

3. Compare `Worst case` with `Actual`. Real calls cost far less than the worst case, but the guard has to assume the worst, because it decides before the reply exists.

4. Run it with a looser cap using `python budget_guard.py --cap 0.002`.

```bash
python budget_guard.py --cap 0.002
```

What you should see: all 12 tickets drafted, well under the cap.

5. Note the last line: in production you also set a monthly spend limit on the Console workspace that owns the key, so even a bug in your guard can't run up an unlimited bill.

## Run it

```bash
python budget_guard.py
python budget_guard.py --cap 0.002
```

## Change one thing

Lower `MAX_TOKENS` to 300 and run `python budget_guard.py` again. The worst case per call drops, so more tickets fit under the same cap. `max_tokens` is a cost control, not only a length control (but set it too low and replies get cut off).

## Check yourself

- Why check the budget before the call, not after it? *After the call the tokens are already billed. Only a check before sending can keep the run under the cap.*
- What is the worst-case cost of one call? *The counted input tokens at the input price plus `max_tokens` at the output price (thinking counts against `max_tokens`).*

## Exam angle

An original exam-style question for this lab, written for this course from the exam guide. It is not a real exam item. Pick an answer before you read on.

Kestrel runs a nightly loop that drafts replies to every open ticket. One night a bug fed it the same 2,000 tickets five times and the bill tripled. What stops a run like this from ever exceeding its budget?

- **A.** Before each call, price the worst case (counted input plus max_tokens) and stop if it could cross the cap.
- **B.** After each call, add up the usage and email the team when the night's total goes over the budget.
- **C.** Lower max_tokens to 50 on every call, so that no single reply can ever cost more than a fraction of a cent.
- **D.** Move the loop to the Batches API, since its 50% discount keeps any repeated run inside the budget.

**Answer: A.** Only a check before sending can hold spend under a cap: the worst case is known in advance. A workspace spend limit in the Console is the outer guard.

Why B fails: Alerts after the money is spent, and the run keeps going. Why C fails: Cuts replies off and still lets an unbounded number of calls run. Why D fails: Halves the price of each duplicate, but nothing caps how many there are.

More practice: the full timed practice exam (53 items, 120 minutes) at https://exams.tertiaryinfotech.com/practice-exams/anthropic/anthropic-ccdv-foundations
