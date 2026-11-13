# Lab 5.4 · Measure the cheapest model against the bar

**Domain 5 · Model Selection and Optimization · Skill 5.3 Model Selection and Tradeoffs (2.7%)** · In class · about 15 minutes · Model: `claude-haiku-5-5`

Model choice is a measurement, not a reputation. You write the bar first (accuracy, speed and cost), run 12 labelled Kestrel tickets through Claude Haiku 5.5, and see whether the cheapest tier clears it. The larger tiers are priced from the same token counts, so you can see what a move up would cost.

## What you will learn

- How to choose a model: a written bar, a labelled test set, then the cheapest model that meets the bar.
- How to measure accuracy, median latency and cost per 1,000 requests from one run.
- Why "use the biggest model to be safe" and "the cheapest is fine, no need to test" are both wrong.

## Files in this folder

| File | What it does |
|---|---|
| `meets_the_bar.py` | Labels the 12 Kestrel tickets with Haiku 5.5, scores them against the answer key, and compares accuracy, median seconds and US$ per 1,000 tickets with the bar; Sonnet 5.5 and Opus 5.5 are priced, not called |

## Before you start

Finish the one-time setup in [labs/README.md](../../README.md): `uv` installed, the `.venv` created with the requirements, and your key in `labs/.env`. Then open a terminal in this folder and activate the environment:

```bash
cd labs/domain-5-model-selection-and-optimization/lab-4-does-haiku-meet-the-bar
source ../../.venv/bin/activate        # Windows PowerShell: ..\..\.venv\Scripts\Activate.ps1
```

## Steps

1. Open `meets_the_bar.py` and read `BAR`: at least 90% accuracy, a median under 2 seconds, under US$0.50 per 1,000 tickets. It is written before any result comes in.

2. Read `EXPECTED` (the answer key) and `SYSTEM` (the label definitions). The test set and the instructions stay the same for every model you try.

3. Run it with `python meets_the_bar.py`.

```bash
python meets_the_bar.py
```

What you should see: one row per ticket with the expected and actual label and the seconds, then a table with Haiku 5.5's measured accuracy, median and cost, and the projected cost of Sonnet 5.5 and Opus 5.5.

4. Read the verdict. If Haiku 5.5 meets the bar, it is the pick: the larger tiers would cost about 20 and 40 times more for the same labels.

5. Look for any `<- miss` rows. A miss on a ticket people would also argue about calls for a clearer label definition or examples, not automatically a bigger model.

## Run it

```bash
python meets_the_bar.py
```

## Change one thing

Raise the bar to `"accuracy": 1.0` and change `effort` from `"low"` to `"medium"`. Run `python meets_the_bar.py` twice. Try effort on one model before you change tier: the docs call it the cheaper lever, and the run-to-run variation shows why one run is not enough.

## Check yourself

- Kestrel will label 40,000 tickets a day. How do you choose the model? *Write the bar, run the labelled set with the same settings, and pick the cheapest model that meets it.*
- Haiku meets the bar on today's test. When should you test again? *On every model upgrade and every prompt change, with the same test set.*

## Exam angle

An original exam-style question for this lab, written for this course from the exam guide. It is not a real exam item. Pick an answer before you read on.

Kestrel will classify about 40,000 tickets a day into eight labels, with p50 latency under 2 seconds and at least 90% accuracy on a labelled test set. How should the team choose the model?

- **A.** Use Opus 5.5 for every ticket, because the most capable model gives the most accurate labels and keeps the 90% bar safe.
- **B.** Run the labelled set on Haiku 5.5 against the written bar; keep it if it passes, or test the next tier up.
- **C.** Use Haiku 5.5 because it is the cheapest and fastest tier, and eight labels are far too simple to need any test.
- **D.** Use Sonnet 5.5 as the safe middle choice, balancing cost and accuracy without spending time on a labelled test.

**Answer: B.** Model choice is a measurement against a written bar. Haiku is the documented fit for high-volume labels, but only the eval shows it meets this bar.

Why A fails: Pays for unneeded capability on every one of 40,000 daily calls. Why C fails: Picks the right tier for the wrong reason: it skips the measurement. Why D fails: A guess that may cost 20 times more than needed.

More practice: the full timed practice exam (53 items, 120 minutes) at https://exams.tertiaryinfotech.com/practice-exams/anthropic/anthropic-ccdv-foundations
