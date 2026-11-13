# Lab 17 · Model tier shootout

**Domain 5 · Model Selection and Optimization · Skill: Model Selection and Tradeoffs (2.7%)** · In class · about 15 minutes

You write down a quality bar, run the same ten labelled Kestrel tickets on Claude Haiku 5.5 and Claude Sonnet 5.5, and let accuracy, latency and cost pick the model.

## The exam question

Kestrel will classify about 40,000 tickets a day into eight labels. The requirement is a p50 latency under 2 seconds and at least 90% accuracy on a labelled test set. How should the team choose the model?

- **A.** Use Opus 5.5 for every ticket, because the most capable model gives the most accurate labels and keeps the 90% bar safe.
- **B.** Use Haiku 5.5 because it is the cheapest and fastest tier, and sorting tickets into eight labels is much too simple to need any test.
- **C.** Run the labelled set on Haiku 5.5 and Sonnet 5.5 with the same settings, and pick the cheapest that meets 90% and the latency bar.
- **D.** Use Sonnet 5.5 as the safe middle choice, balancing cost and accuracy without spending time building a labelled test.

**Answer: C.** Model choice is a measurement against a written bar. Haiku is the documented fit for high-volume classification, but only the eval shows it meets this bar on these labels.

Why A fails: Pays for unneeded capability on every one of 40,000 daily calls. Why B fails: Skips the measurement. Why D fails: A guess that may cost 20 times more than needed.

## What you will see

| | |
|---|---|
| Tempting design | Pick a model by reputation: the biggest for safety, or the cheapest without testing. |
| Right design | One eval set, one prompt, one set of settings (`effort: low`, structured output), every tier measured, and the cheapest model at or above the bar chosen. |
| Evidence | Per-ticket results, then accuracy, median seconds, cost for this run and projected cost per 1,000 tickets for each model, and the pick. |

## Run it

From this folder:

```bash
uv run lab.py --offline          # scripted replies: free, no sign-in
uv run lab.py                    # live: 10 tickets on Haiku 5.5 and Sonnet 5.5
uv run lab.py --opus             # also Opus 5.5 (adds about 3 US cents)
```

Live runs need `ant auth login` once (see [the labs README](../README.md)). A live run costs about 1.3 US cents, almost all of it on Sonnet.

## Steps

1. Open `evalset.jsonl`: ten Kestrel tickets with the label a supervisor agreed on. T-204 carries a prompt injection, so its label is `suspicious`.
2. Read `SYSTEM` and `FORMAT` in `lab.py`. Structured outputs (`output_config.format` with an `enum`) mean every reply is one valid label, so grading is a plain compare.
3. Run it live. Read the scoreboard. Haiku is often as accurate as Sonnet here, at about a twentieth of the cost per 1,000 tickets.
4. Note `BAR` at the top of `lab.py`. It was set before any results came in. Moving the bar after seeing results is how teams talk themselves into the model they wanted.
5. Run `--opus` if you want to see the top tier on the same set.

## Check yourself

- When does tuning effort beat switching models? *Often. The docs suggest trying a lower or higher effort on the same model before moving tiers, and judging cost per completed task, not per request.*
- After moving to a newer model, the old code returns 400 on `temperature` and on a prefilled assistant turn. Prompt problem? *No. Those are breaking API changes across releases. A changed default effort or tokenizer is the quieter kind: no error, different output or cost. Rerun your eval on every upgrade.*

## Change one thing

Raise `BAR` to `1.0` and add a hard ticket to `evalset.jsonl` with its own text, for example `{"ticket": "X-1", "body": "Jacket is a size too big and the zip broke on day one.", "expected": "defect"}`. Rerun live. Watch whether the pick moves up a tier, and what that costs per 1,000 tickets.

## Files

- `lab.py`: the runner, the grader, the scoreboard and the pick.
- `evalset.jsonl`: ten ticket ids with expected labels.
- `../kit/ccdvf.py`: shared helpers (sign-in, offline replies, cost, checks).
- `../kit/data/tickets.jsonl`: the ticket text.
