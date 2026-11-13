# Lab 04 · Requirements to design

**Domain 2 · Applications and Integration · Skill: Understanding Requirements (3.4%)** · In class · about 15 minutes

You take a business brief from Kestrel's Head of Support, split it into functional and infrastructure requirements, and let each requirement decide a design choice: realtime or batch, model tier, platform.

## The exam question

Kestrel's support head wants live-chat reply drafts whose first words appear within 2 seconds, nightly ticket tags read at 9am, model inference in the US only, and every bill through the company's AWS account. Which design meets every requirement?

- **A.** Amazon Bedrock for both workloads: streamed calls for the drafts, and the Message Batches API for the nightly tags.
- **B.** Claude Platform on AWS: streamed Messages calls for drafts, Message Batches for tags, US-only inference per request.
- **C.** The Claude API with one realtime, non-streamed call per ticket for both the drafts and the tags, paid by company card.
- **D.** Amazon Bedrock billed through the AWS account, with streamed drafts and realtime tagging calls spread through the night.

**Answer: B.** Only Claude Platform on AWS meets all four: AWS billing, Message Batches for the tags, US-only inference (`inference_geo`), and streaming for the 2-second target.

Why A fails: Bedrock offers neither Message Batches nor `inference_geo`, so the batch plan and the US-only rule both fail. Why C fails: Breaks AWS billing, pays full price for tags nobody waits for, and shows nothing until each draft is done. Why D fails: Meets AWS billing, but Bedrock can't pin inference to the US, and the tags pay full price.

## What you will see

| | |
|---|---|
| Tempting design | Pick a platform and a model first, then discover the US-only and AWS billing rules later. |
| Right design | Split the brief into typed requirements, put a number on each, and let the hard constraints remove options. |
| Evidence | Claude returns the requirements as structured JSON, code maps each to a decision (USD 895 a month, under budget), the vague "accurate" line is flagged, and the naive design breaks three requirements. |

## Run it

From this folder:

```bash
uv run lab.py --offline          # scripted extraction: free, no sign-in
uv run lab.py                    # live: Claude extracts the requirements
uv run lab.py --naive            # also score the tempting design
```

Live runs need `ant auth login` once (see [the labs README](../README.md)). A live run costs well under 0.1 US cents on `claude-haiku-5-5`.

## Steps

1. Read `requirements.md`. Before you run anything, mark each line F (functional) or I (infrastructure). Some lines hold both.
2. Run `uv run lab.py --offline`. Step 1 prints one row per requirement, with its type, kind and number.
3. Find `SCHEMA` in `lab.py`. `kind` is an enum and `number` may be `null`. A requirement with no number stays `null` rather than being invented.
4. Find `decide()`. Each choice records the requirement that forced it. Note how the platform is chosen: by the features the other requirements need, before any price.
5. Run it live with `--naive`. Compare Claude's split with yours, and read the three requirements the tempting design breaks.

## Check yourself

- Why is "the drafts should be accurate" flagged rather than used? *It has no number, so it can't be tested, and it can't tell you whether a cheaper model is good enough. Agree a target score on a test set first.*
- Why is Sonnet chosen for drafts, not Opus? *Opus drafts alone would cost about USD 1,780 a month at this volume with the 1.1x US-only price. The budget is the hard constraint.*

## Change one thing

Edit line 4 of `requirements.md` to "under USD 2,500 a month" and run it live. The same code now chooses Opus for drafts. Nothing in `decide()` changed: the requirement did.

## Files

- `lab.py`: the extraction call, the decision table and the naive design check.
- `requirements.md`: the business brief from Kestrel's Head of Support.
- `../kit/ccdvf.py`: shared helpers (sign-in, offline replies, cost, checks).
