# Lab 2.6 · Half price: tag tickets with the Batches API

**Domain 2 · Applications and Integration · Skill 2.3 Claude API Mechanics (6.8%)** · In class · about 15 minutes · Model: `claude-haiku-5-5`

Kestrel tags every ticket overnight, and nobody reads the tags before morning. You send all 12 tickets as one Message Batch at half the price, then match each result to its ticket by `custom_id`.

## What you will learn

- When to use the Message Batches API: work nobody is waiting for, at 50% of the price, finished within 24 hours (usually much sooner).
- Why every request needs a `custom_id`: results come back in any order.
- How to poll a batch, read each result's type (`succeeded`, `errored`, `canceled`, `expired`) and resubmit only the failures.

## Files in this folder

| File | What it does |
|---|---|
| `batch.py` | Submits 12 labelling requests as one batch, polls until it ends (or a time limit), then matches results by `custom_id` |

## Before you start

Finish the one-time setup in [labs/README.md](../../README.md): `uv` installed, the `.venv` created with the requirements, and your key in `labs/.env`. Then open a terminal in this folder and activate the environment:

```bash
cd labs/domain-2-applications-and-integration/lab-6-message-batches
source ../../.venv/bin/activate        # Windows PowerShell: ..\..\.venv\Scripts\Activate.ps1
```

## Steps

1. Open `batch.py` and find `"custom_id": t["id"]`. Every request is named after its ticket.

2. Submit the batch with `python batch.py`. It polls every 10 seconds for up to 10 minutes.

```bash
python batch.py
```

What you should see: the batch id (also saved to `out/last_batch.txt`), status lines while it runs (often 1 to 5 minutes), then the order the results arrived in, which is not the order you sent them.

3. Compare the two order lines. Code that zipped the ticket list with the results would put labels on the wrong tickets. The `Matched by custom_id` table is right for every ticket.

4. If the batch was still running when the script stopped, nothing is lost. Fetch it later with `python batch.py --check last`.

```bash
python batch.py --check last
```

5. Read the cost line at the end: the batch price is half the realtime price for the same tokens.

## Run it

```bash
python batch.py
python batch.py --check last
```

## Change one thing

Run `python batch.py --wait 20`. The script stops waiting after 20 seconds and tells you how to fetch the results later. That is how a real overnight job works: submit, store the batch id, collect in the morning.

## Check yourself

- The morning report shows tags on the wrong tickets. The code zips inputs with batch results. What is the fix? *Store each result under its `custom_id`. Batch results come back in any order.*
- A live chat reply must start within 2 seconds. Batch or realtime? *Realtime with streaming. A batch can take up to 24 hours. It is for work nobody is waiting for.*

## Exam angle

An original exam-style question for this lab, written for this course from the exam guide. It is not a real exam item. Pick an answer before you read on.

Kestrel tags 40,000 tickets each night with the Message Batches API. A reviewer finds that many tags in the morning report belong to other tickets. The code zips the input list with the batch results. What is the fix?

- **A.** Move the job to synchronous Messages API calls made one ticket at a time, so results come back in the order of the inputs.
- **B.** Sort the batch results by the time each request finished processing, then zip them with the input list in submission order.
- **C.** Split the job into batches of 100 requests each, so every batch is small enough for its results to come back in order.
- **D.** Store each result under its custom_id, set to the ticket id at creation, and resubmit only errored or expired requests.

**Answer: D.** Batch results come back in any order. custom_id is the only link between a request and its result, and the result type says what to resubmit.

Why A fails: Fixes the order by paying double and losing the batch discount, for a report nobody reads until morning. Why B fails: Completion order isn't request order either. Matching must use custom_id. Why C fails: Smaller batches still return results in any order, and add overhead.

More practice: the full timed practice exam (53 items, 120 minutes) at https://exams.tertiaryinfotech.com/practice-exams/anthropic/anthropic-ccdv-foundations
