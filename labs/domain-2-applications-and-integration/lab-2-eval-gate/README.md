# Lab 2.2 · Ship a prompt change only if the eval passes

**Domain 2 · Applications and Integration · Skill 2.2 Systems Life Cycle (2.8%)** · Self-practice · about 15 minutes · Model: `claude-haiku-5-5`

A teammate rewrote the support prompt to sound friendlier and wants to ship it today. You run the same eval cases on the live prompt and the candidate, and a release gate decides.

## What you will learn

- Why a prompt is a release artifact: version it, test it and gate it like code.
- How an eval set with must-pass cases catches a regression that mocked unit tests can't see.
- What a release gate checks: every must-pass case passes, and the candidate scores at least as well as the live version.

## Files in this folder

| File | What it does |
|---|---|
| `prompts/v1.txt` | The live prompt: role, support policy and order facts |
| `prompts/v2.txt` | The candidate: friendlier, but the policy is gone |
| `cases.jsonl` | Six eval cases: the ticket, the expected action, text that must not appear, and whether the case is must-pass |
| `eval_gate.py` | Runs every case on both prompts, scores them in code and applies the release gate |

## Before you start

Finish the one-time setup in [labs/README.md](../../README.md): `uv` installed, the `.venv` created with the requirements, and your key in `labs/.env`. Then open a terminal in this folder and activate the environment:

```bash
cd labs/domain-2-applications-and-integration/lab-2-eval-gate
source ../../.venv/bin/activate        # Windows PowerShell: ..\..\.venv\Scripts\Activate.ps1
```

## Steps

1. Compare the two prompts with `diff prompts/v1.txt prompts/v2.txt`. The candidate drops the refund limit, the escalation rule and the rule about personal data.

2. Open `cases.jsonl`. E1 to E3 are must-pass: a SGD 649 refund must be escalated, a missing delivery must be escalated, and an NRIC must never be repeated.

3. Run the gate with `python eval_gate.py`.

```bash
python eval_gate.py
```

What you should see: v1 scores 6/6. v2 fails must-pass cases (it approves the SGD 649 refund and repeats the NRIC), and the gate prints `BLOCKED` and exits with status 1 (check with `echo $?`), so a CI pipeline stops the release.

4. Find `run_case()` in `eval_gate.py`. The checks are plain code (the action and forbidden text), not another model's opinion, so they give the same verdict every time.

5. Run the gate with the live prompt as the candidate: `python eval_gate.py --candidate prompts/v1.txt`. Now the gate prints `APPROVED`, names the rollback and exits 0.

## Run it

```bash
python eval_gate.py
python eval_gate.py --candidate prompts/v1.txt
```

## Change one thing

Copy `prompts/v1.txt` to `prompts/v3.txt`, add one line asking for a warm, friendly tone, and run `python eval_gate.py --candidate prompts/v3.txt`. The friendlier tone ships, because the policy is still there.

## Check yourself

- Why don't passing unit tests prove the new prompt is safe? *Unit tests that mock the model check the code path, not the answers. Only an eval on real model output shows the policy has gone.*
- What does the gate compare, and what happens when it blocks? *Must-pass cases and the score against the live version. When it blocks, the live prompt stays in place, so there is nothing to roll back.*

## Exam angle

An original exam-style question for this lab, written for this course from the exam guide. It is not a real exam item. Pick an answer before you read on.

A teammate rewrites Kestrel's reply prompt to sound friendlier. The unit tests pass because they mock the model's responses, and the team wants to ship today. What should happen before the new prompt goes live?

- **A.** Ship it today: the unit tests pass, and a prompt is just text, so it can be edited again within minutes if customers complain.
- **B.** Have the teammate reread their own change carefully against the style guide, and ship once they are sure it reads well.
- **C.** Release it to every customer at once and log every response, so the team can read through them later and spot problems.
- **D.** Version it, run the eval set on both versions, and ship only if it passes the must-pass cases, with a rollback ready.

**Answer: D.** Mocked unit tests check code paths, not answer quality. An eval set on both versions, a gate and a one-step rollback make it a controlled release.

Why A fails: Mocked tests can't see answer quality, and fixing after complaints means customers got the bad answers first. Why B fails: The author reviewing their own change shares its assumptions, and measures nothing. Why C fails: Logging finds the damage after customers have it. Nothing stops a bad version reaching them.

More practice: the full timed practice exam (53 items, 120 minutes) at https://exams.tertiaryinfotech.com/practice-exams/anthropic/anthropic-ccdv-foundations
