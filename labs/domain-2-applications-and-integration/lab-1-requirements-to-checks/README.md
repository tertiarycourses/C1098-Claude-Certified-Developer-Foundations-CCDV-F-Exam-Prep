# Lab 2.1 · Turn each requirement into a check you can run

**Domain 2 · Applications and Integration · Skill 2.1 Understanding Requirements (3.4%)** · In class · about 10 minutes · Model: `claude-haiku-5-5`

Kestrel's support head wants every ticket labelled "quickly, cheaply and correctly". You turn that wish into four numbered requirements and check each one on real calls.

## What you will learn

- How to turn a vague wish into requirements with a number on each: allowed labels, valid JSON, seconds per ticket, dollars per ticket.
- How to check functional requirements (the right label, valid JSON) and non-functional ones (latency, cost) in the same run.
- How a JSON schema in `output_config.format` makes the "allowed labels only" requirement hold by construction.

## Files in this folder

| File | What it does |
|---|---|
| `acceptance.py` | Labels six tickets from `labs/data/tickets.jsonl` and checks requirements R1 to R4 on every call |

## Before you start

Finish the one-time setup in [labs/README.md](../../README.md): `uv` installed, the `.venv` created with the requirements, and your key in `labs/.env`. Then open a terminal in this folder and activate the environment:

```bash
cd labs/domain-2-applications-and-integration/lab-1-requirements-to-checks
source ../../.venv/bin/activate        # Windows PowerShell: ..\..\.venv\Scripts\Activate.ps1
```

## Steps

1. Open `acceptance.py` and read the docstring at the top: the four requirements R1 to R4, each with a number you can test.

2. Find `MAX_SECONDS` and `MAX_COST_USD`. These two lines are the non-functional requirements, written as code.

3. Run the checks with `python acceptance.py`.

```bash
python acceptance.py
```

What you should see: one row per ticket with its label, PASS for R1 to R4, the seconds each call took and its cost (well under US$0.001), then `ALL REQUIREMENTS MET`.

4. Find `SCHEMA`. The `enum` lists the allowed labels, so Claude can only answer with one of them. R1 is enforced by the request, and the check proves it.

5. Find the `effort: "low"` setting. Labelling is a simple task, so low effort keeps it fast and cheap, which is what R3 and R4 ask for.

## Run it

```bash
python acceptance.py
```

## Change one thing

Set `MAX_SECONDS = 0.5` and run it again. Every row fails R3, even though the labels are still right. A requirement with a number can fail, which is the point: "fast" can't fail, "under 0.5 seconds" can. Set it back to 8.0.

## Check yourself

- Which of R1 to R4 are functional and which are non-functional? *R1 and R2 describe what the system does (a valid label, readable JSON). R3 and R4 describe how well it does it (latency and cost).*
- Why measure on real calls instead of reading the model's documentation? *Latency and cost depend on your prompt, your inputs and the model's output length. Only a run with your data shows whether you meet the number.*

## Exam angle

An original exam-style question for this lab, written for this course from the exam guide. It is not a real exam item. Pick an answer before you read on.

Kestrel's support head asks for ticket labelling that is 'fast, cheap and accurate', and wants to sign off the design next week. What should the developer do first?

- **A.** Choose the most capable model, so accuracy is never in doubt, then tune speed and cost after launch.
- **B.** Build a prototype on the cheapest model and ask the support head whether it feels fast enough.
- **C.** Put a number on each word (seconds and cost per ticket, a target score) and test against those numbers.
- **D.** Add 'be fast, cheap and accurate' to the system prompt, so the model keeps all three priorities in mind on every ticket.

**Answer: C.** A requirement without a number can't pass or fail. Seconds, cost per ticket and a target score turn the wish into checks you run on real calls.

Why A fails: Spends on capability before anyone knows the bar, and leaves speed and cost unmeasured. Why B fails: 'Feels fast enough' is an opinion, not a test. Nothing tells you when the design meets the brief. Why D fails: The model can't measure its own latency or cost. Requirements are checked in code, not requested in prompts.

More practice: the full timed practice exam (53 items, 120 minutes) at https://exams.tertiaryinfotech.com/practice-exams/anthropic/anthropic-ccdv-foundations
