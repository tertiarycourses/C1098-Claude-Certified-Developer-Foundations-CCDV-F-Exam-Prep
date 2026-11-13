# Lab 4.3 · Log every call to a trace file, then find the bad one

**Domain 4 · Eval, Testing, and Debugging · Skill 4.1 Debugging and Error Handling (2.6%)** · Self-practice · about 15 minutes · Model: `claude-haiku-5-5`

When a pipeline misbehaves, the question is which call failed and why. You wrap every call in a function that writes one line of JSON per call to a trace file, run a small pipeline with two hidden config bugs, and let the trace point at them.

## What you will learn

- What a useful trace line holds: the step, request id, model, outcome, `stop_reason`, tokens, latency and cost.
- How to log failed calls too: an error is a trace line, not a gap.
- How to tell a config fault (the same error on every call in one step) from a model problem.

## Files in this folder

| File | What it does |
|---|---|
| `trace.py` | Runs classify, draft and summary for three tickets through `traced_call()`, writes `out/trace.jsonl`, then reads the trace back and reports the failing and truncated calls |

## Before you start

Finish the one-time setup in [labs/README.md](../../README.md): `uv` installed, the `.venv` created with the requirements, and your key in `labs/.env`. Then open a terminal in this folder and activate the environment:

```bash
cd labs/domain-4-eval-testing-and-debugging/lab-3-trace-every-call
source ../../.venv/bin/activate        # Windows PowerShell: ..\..\.venv\Scripts\Activate.ps1
```

## Steps

1. Open `trace.py` and read `traced_call()`. It times the call, catches API errors, and appends one JSON line to `out/trace.jsonl` either way.

2. Run the pipeline with `python trace.py`.

```bash
python trace.py
```

What you should see: a table of nine calls. The three `summary` calls show `NotFoundError 404`; the three `draft` calls show `ok` but `stop_reason` `max_tokens`. Then "What the trace says" names both problems, the slowest call and the total cost.

3. Open `out/trace.jsonl`. Each line is one call. Find the `request_id` of a failed call: that is what you would quote to support.

4. Now find the two bugs in `CONFIG` at the top of the file. The trace already told you where to look: the `summary` model id uses a dot (`claude-haiku-5.5`), and the `draft` step's `max_tokens` is 120.

5. Fix both: set the summary model to `MODEL` and the draft `max_tokens` to 1024. Run `python trace.py` again. Every row should read `ok` and `end_turn`.

## Run it

```bash
python trace.py
```

## Change one thing

After the fix, add `"latency_budget_ms": 1500` to the `draft` config and make the report flag every call slower than its step's budget. A trace is only useful if someone (or something) reads it against a rule.

## Check yourself

- All three `summary` calls fail with the same 404. Model problem or integration problem? *Integration: the same error on every call in one step points at that step's config, here the model id.*
- Why log a call that raised an exception? *Because the failure is the event you need to find later. Its status and request id belong in the trace like any other call.*

## Exam angle

An original exam-style question for this lab, written for this course from the exam guide. It is not a real exam item. Pick an answer before you read on.

Kestrel's three-step pipeline (classify, draft, summary) sometimes produces incomplete results. The team has only the final outputs, not per-call data. What should it add first to find which step fails, and why?

- **A.** A trace line per call: step, request id, model, outcome, stop_reason, tokens and latency, failures included.
- **B.** A larger model for every step, so that each call fails less often and the faulty step stops failing on its own.
- **C.** A retry around the whole pipeline, so that an incomplete run is repeated until the final output looks complete.
- **D.** A longer system prompt that asks Claude to report any problem it hits, so the outputs explain their own failures.

**Answer: A.** A per-call trace shows which step failed and how: the same 404 in one step is config, max_tokens in another is a budget. Without it, you guess.

Why B fails: Changes the model before anyone knows the cause, which may be a config typo. Why C fails: Repeats a deterministic failure and hides how often it happens. Why D fails: A model can't report an HTTP error on a call that never reached it.

More practice: the full timed practice exam (53 items, 120 minutes) at https://exams.tertiaryinfotech.com/practice-exams/anthropic/anthropic-ccdv-foundations
