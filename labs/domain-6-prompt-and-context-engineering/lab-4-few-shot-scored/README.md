# Lab 6.4 · Zero-shot versus three examples, scored

**Domain 6 · Prompt and Context Engineering · Skill 6.2 Prompt Engineering (4.6%)** · In class · about 15 minutes · Model: `claude-haiku-5-5`

You classify all 12 Kestrel tickets into six labels with two prompts: zero-shot (the labels only) and few-shot (the same labels plus three examples). Both are scored against the right answers, so you decide with a number instead of by eye.

## What you will learn

- Zero-shot versus few-shot prompting, and what examples are for: the edge cases the label names don't settle.
- How to build a small eval set: inputs plus the label the support team agrees is right (`GOLD`).
- Why examples must not come from the test set you score on.
- Why `effort: "low"` suits short classification calls on Haiku 5.5.

## Files in this folder

| File | What it does |
|---|---|
| `few_shot.py` | Classifies the 12 tickets with each prompt (24 calls), prints every miss and the accuracy of both |

## Before you start

Finish the one-time setup in [labs/README.md](../../README.md): `uv` installed, the `.venv` created with the requirements, and your key in `labs/.env`. Then open a terminal in this folder and activate the environment:

```bash
cd labs/domain-6-prompt-and-context-engineering/lab-4-few-shot-scored
source ../../.venv/bin/activate        # Windows PowerShell: ..\..\.venv\Scripts\Activate.ps1
```

## Steps

1. Open `few_shot.py` and read `GOLD`: the label for each of the 12 tickets. This is the eval set.

2. Read `ZERO_SHOT` and `FEW_SHOT`. The only difference is the `<examples>` block, and none of its tickets are in the eval set.

3. Run the script with `python few_shot.py`. It takes about 30 seconds.

```bash
python few_shot.py
```

What you should see: each prompt's misses and accuracy. A typical run: zero-shot 11/12 (gift wrap T-212 labelled `product`), few-shot 12/12.

4. Look at the miss. Is gift wrapping an `order_change` or a `product` question? The label names don't say. The gift-message example settles it.

5. Read the closing line: keep a prompt change only if the score goes up on the same labelled set.

## Run it

```bash
python few_shot.py
```

## Change one thing

Remove the gift-message example from `FEW_SHOT` and run it again. If T-212 goes back to `product`, the score shows that this example was doing the work. Results can vary a little between runs, so run it twice before you decide.

## Check yourself

- Why must the examples not be tickets from the eval set? *A prompt scored on its own examples looks better than it is. The score must come from inputs the prompt hasn't seen.*
- Three replies look right when you read them. Is the prompt done? *No. Score it on a labelled set and compare it with the version before.*

## Exam angle

An original exam-style question for this lab, written for this course from the exam guide. It is not a real exam item. Pick an answer before you read on.

Kestrel's ticket-triage prompt says 'What kind of ticket is this?' and the answers rarely match the six labels the routing code expects. What should the team do first?

- **A.** List the six labels and rules in the system prompt, add three examples, ask for the label alone, and score both prompts on labelled data.
- **B.** Switch to the largest available model, which infers intent better, keep the current prompt as it is, and spot-check twenty of its replies.
- **C.** Prefill the assistant turn with the start of a label, such as 'Label:', so every reply begins in the format the router expects.
- **D.** Add 'USE THE LABELS' in capital letters three times to the user message, then check a few replies by eye to confirm it worked.

**Answer: A.** Stated labels, examples for edge cases and a label-only output fix the cause. Scoring both versions on one labelled set proves it.

Why B fails: The labels were never stated; a bigger model can't guess them reliably. Why C fails: Prefill returns a 400 on current models, and it still never says what the six labels are. Why D fails: Emphasis isn't clarity, and nothing measures whether it helped.

More practice: the full timed practice exam (53 items, 120 minutes) at https://exams.tertiaryinfotech.com/practice-exams/anthropic/anthropic-ccdv-foundations
