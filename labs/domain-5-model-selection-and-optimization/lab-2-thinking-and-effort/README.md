# Lab 5.2 · Effort low, medium, high: tokens, time and answer

**Domain 5 · Model Selection and Optimization · Skill 5.1 LLM Fundamentals (5.2%)** · In class · about 15 minutes · Model: `claude-haiku-5-5`

Claude Haiku 5.5 thinks before it answers, and the `effort` setting decides how hard it tries. You send one multi-step policy question at three effort levels and compare the thinking, the time, the cost and the answer.

## What you will learn

- How to set effort: `output_config={"effort": "low"}` (levels `low`, `medium`, `high`, `xhigh`, `max`; the default is `medium`).
- That thinking tokens are output tokens: you pay for them and they count against `max_tokens`.
- That more effort is not always a better answer: measure whether the extra tokens buy anything.
- Why `budget_tokens` is gone: adaptive thinking plus effort replaces it on current models.

## Files in this folder

| File | What it does |
|---|---|
| `effort.py` | Sends the same three-customer refund question at effort low, medium and high, and prints thinking tokens, output tokens, seconds, cost and each final decision |

## Before you start

Finish the one-time setup in [labs/README.md](../../README.md): `uv` installed, the `.venv` created with the requirements, and your key in `labs/.env`. Then open a terminal in this folder and activate the environment:

```bash
cd labs/domain-5-model-selection-and-optimization/lab-2-thinking-and-effort
source ../../.venv/bin/activate        # Windows PowerShell: ..\..\.venv\Scripts\Activate.ps1
```

## Steps

1. Open `effort.py` and read `question`: three refund requests that need the 30-day rule, the SGD 200 limit and the 90-day replacement rule.

2. Run it with `python effort.py`.

```bash
python effort.py
```

What you should see: three rows. Thinking and output tokens, seconds and cost rise from `low` to `high`, and each row ends with the three decisions.

3. Compare the decisions with the policy's answer printed at the bottom: refund now, refund after supervisor approval, replacement only.

4. Decide which effort level you would ship for this task. If `low` already gets all three right, `medium` and `high` cost more for the same answer.

5. Find `max_tokens=8000` in the code. It has to leave room for the thinking as well as the reply: thinking counts against it.

## Run it

```bash
python effort.py
```

## Change one thing

Set `max_tokens=8000` to `max_tokens=300` and run `python effort.py` again. At high effort the thinking can use up the budget, `stop_reason` becomes `max_tokens`, and the final lines go missing. Set it back to 8000.

## Check yourself

- Your summaries are correct at effort `low`. Should you raise effort to `high` to be safe? *No. Measure first: if `low` meets the bar, higher effort only adds tokens, time and cost.*
- Where do thinking tokens show up on the bill? *In `output_tokens` (also broken out in `output_tokens_details.thinking_tokens`). They are billed at the output price.*

## Exam angle

An original exam-style question for this lab, written for this course from the exam guide. It is not a real exam item. Pick an answer before you read on.

A Kestrel triage step answers correctly at effort low with about 300 thinking tokens. A teammate wants to set effort to high on every call 'to be safe'. What is the best response?

- **A.** Keep effort low unless an eval shows a gap: high costs more tokens and time for the same answer.
- **B.** Set effort to high, since more thinking always makes an answer more accurate and adds no extra cost.
- **C.** Replace effort with a fixed thinking budget_tokens of 4,000, which gives finer control on Haiku 5.5.
- **D.** Turn thinking off and set temperature to 0, which makes every answer cheaper and fully deterministic.

**Answer: A.** Thinking tokens are billed as output. When low already meets the bar, higher effort adds tokens and time, not accuracy. Raise it for a measured gap.

Why B fails: Thinking tokens are billed output, and more effort can't fix what low already gets right. Why C fails: budget_tokens returns a 400 on Haiku 5.5, which uses adaptive thinking with effort. Why D fails: temperature returns a 400 on API 2026-10-21, and no setting makes output fully deterministic.

More practice: the full timed practice exam (53 items, 120 minutes) at https://exams.tertiaryinfotech.com/practice-exams/anthropic/anthropic-ccdv-foundations
