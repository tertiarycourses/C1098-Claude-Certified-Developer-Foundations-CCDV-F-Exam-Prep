# Lab 2.4 · Stream the reply: curl events, then the SDK

**Domain 2 · Applications and Integration · Skill 2.3 Claude API Mechanics (6.8%)** · In class · about 10 minutes · Model: `claude-haiku-5-5`

A customer is waiting in live chat. You stream Claude's reply, first as raw server-sent events with curl, then with the SDK, and measure when the first words appear.

## What you will learn

- What `"stream": true` changes: the response arrives as a sequence of server-sent events instead of one JSON body.
- The event order: `message_start`, then `content_block_start`, many `content_block_delta`, `content_block_stop`, then `message_delta` (with the `stop_reason`) and `message_stop`.
- Why streaming matters for people: the total time barely changes, but the time to the first words drops.

## Files in this folder

| File | What it does |
|---|---|
| `stream.sh` | Streams a reply with curl, saves the raw events to `out/events.txt` and counts each event type |
| `stream.py` | Makes the same call without and with streaming, prints the text as it arrives, and times both |

## Before you start

Finish the one-time setup in [labs/README.md](../../README.md): `uv` installed, the `.venv` created with the requirements, and your key in `labs/.env`. Then open a terminal in this folder and activate the environment:

```bash
cd labs/domain-2-applications-and-integration/lab-4-streaming
source ../../.venv/bin/activate        # Windows PowerShell: ..\..\.venv\Scripts\Activate.ps1
```

On Windows, run the `.sh` scripts in Git Bash or WSL. The Python scripts run in any terminal.

## Steps

1. Run the curl version with `bash stream.sh`. The `-N` flag stops curl buffering, so each event prints as it arrives.

```bash
bash stream.sh
```

What you should see: a count for each event type in arrival order, with many `content_block_delta` events, and the first `text_delta` holding the first few characters.

2. Open `out/events.txt`. Each event is an `event:` line and a `data:` line of JSON. Find `message_delta`: it carries the `stop_reason` and the final output token count.

3. Run the Python version with `python stream.py`.

```bash
python stream.py
```

What you should see: the non-streamed call shows nothing for about 2 to 3 seconds; the streamed call prints its first words in under a second, and both finish at about the same time.

4. Open `stream.py` and find `client.messages.stream(...)`. `stream.text_stream` gives you the text as it arrives, and `stream.get_final_message()` gives you the whole message at the end, with `stop_reason` and `usage`.

## Run it

```bash
bash stream.sh
python stream.py
```

## Change one thing

In `stream.py`, change the request to ask for "fifteen short sentences" and run it again. The non-streamed wait grows with the reply, but the streamed first words still appear in about the same time. Long answers are where streaming helps most.

## Check yourself

- Does streaming make Claude generate faster? *No. The total time is about the same. The user starts reading sooner, which is what "feels fast" means in a chat.*
- Where do you find the `stop_reason` in a stream? *In the `message_delta` event near the end, or from `get_final_message()` in the SDK.*

## Exam angle

An original exam-style question for this lab, written for this course from the exam guide. It is not a real exam item. Pick an answer before you read on.

Kestrel's live-chat replies take about 6 seconds to appear, and customers leave after 3 seconds of a blank screen. The total generation time can't be cut without hurting quality. What should the developer change?

- **A.** Stream the reply, so the first words show within a second while the rest is still being written.
- **B.** Send the requests through the Message Batches API, which processes each reply at half the usual price.
- **C.** Raise max_tokens, so Claude has more room to finish each reply and returns it in a single response.
- **D.** Retry any reply that takes longer than 3 seconds, so a faster attempt replaces the slow one.

**Answer: A.** Streaming doesn't shorten the total time; it shows text as it is generated, so the customer reads within a second instead of facing a blank screen.

Why B fails: Batches can take up to 24 hours. They suit work nobody is waiting for, not live chat. Why C fails: max_tokens is a cap, not a speed setting. The wait for the full reply stays the same. Why D fails: Doubles the calls and cost, and the retry takes about as long as the first attempt.

More practice: the full timed practice exam (53 items, 120 minutes) at https://exams.tertiaryinfotech.com/practice-exams/anthropic/anthropic-ccdv-foundations
