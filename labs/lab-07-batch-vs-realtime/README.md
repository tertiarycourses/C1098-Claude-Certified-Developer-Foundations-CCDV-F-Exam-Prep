# Lab 07 · Batch vs realtime

**Domain 2 · Applications and Integration · Skill: Claude API Mechanics (6.8%)** · In class · about 15 minutes

Nobody reads Kestrel's ticket tags before 9am, so the tagging job goes through the Message Batches API at half price. You see results come back out of order, and why only `custom_id` puts each tag on the right ticket.

## The exam question

Kestrel tags 40,000 tickets each night with the Message Batches API. A reviewer finds that many tags in the morning report belong to other tickets. The code zips the input list with the batch results. What is the fix?

- **A.** Move the job to synchronous Messages API calls made one ticket at a time, so results come back in the order of the inputs.
- **B.** Store each result under its `custom_id`, set to the ticket id at creation, and resubmit only errored or expired requests.
- **C.** Sort the batch results by the time each request finished processing, then zip them with the input list in submission order.
- **D.** Split the job into batches of 100 requests each, so every batch is small enough for its results to come back in order.

**Answer: B.** Batch results come back in any order. `custom_id` is the only link between a request and its result, and the result type says what to resubmit.

Why A fails: Fixes the order by paying double and losing the batch discount, for a report nobody reads until morning. Why C fails: Completion order isn't request order either. Matching must use `custom_id`. Why D fails: Smaller batches still return results in any order, and add overhead.

## What you will see

| | |
|---|---|
| Tempting design | Zip the input list with the results, assuming they come back in the order they were sent. |
| Right design | Every request gets `custom_id` = ticket id; results are stored by it; only failed ones are resubmitted. |
| Evidence | The arrival order, the zip putting tags on the wrong tickets, `custom_id` mapping every one right (Claude echoes the ticket id, so the check is real), and the cost at 50%. |

## Run it

From this folder:

```bash
uv run lab.py --offline                  # a fake batch of all 12 tickets: shuffled, one errored
uv run lab.py                            # live: a real batch of 4 tickets
uv run lab.py --poll-max 60              # live, but stop waiting after a minute
uv run lab.py --fetch msgbatch_...       # collect a batch you created earlier
```

Live runs need `ant auth login` once (see [the labs README](../README.md)). A live batch of 4 costs about 0.01 US cents on `claude-haiku-5-5`. Most small batches end in a few minutes, but the API only promises 24 hours. If yours is still processing at `--poll-max` (default 600 seconds), the lab prints the batch id and exits cleanly; fetch the results later with `--fetch`. Results stay available for 29 days.

## Steps

1. Run `uv run lab.py --offline`. Read the arrival order, then the "by position" line.
2. Find `request()` in `lab.py`. The `custom_id` is the ticket id, and the schema asks Claude to echo it, so the lab can prove each tag landed on the right ticket.
3. Find the results loop. Each result is handled by its type. T-210 fails offline: it goes on the resubmit list, and nothing else is retried.
4. Start the live run now, and do the next skill's slides while it polls. Read the result when it finishes.
5. If the live run timed out, run the `--fetch` command it printed.

## Check yourself

- When is realtime the right call, even though batch is half price? *When someone is waiting: chat, a live agent loop, anything user-facing. Batch can take up to 24 hours.*
- Can you use Message Batches on Amazon Bedrock? *No. Bedrock, Google-managed Google Cloud and Foundry don't offer it. The Claude API and Claude Platform on AWS do.*

## Change one thing

Run `uv run lab.py --n 8` for a bigger live batch. Does the arrival order still match the request order? Even if it does, nothing promised it.

## Files

- `lab.py`: batch creation, polling, result handling and both mappings.
- `../kit/data/tickets.jsonl`: the 12 Kestrel tickets.
- `../kit/ccdvf.py`: shared helpers.
