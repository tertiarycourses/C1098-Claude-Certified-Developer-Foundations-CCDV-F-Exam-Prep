# Lab 06 · Streaming, stop reasons, vision and thinking

**Domain 2 · Applications and Integration · Skill: Claude API Mechanics (6.8%)** · In class · about 15 minutes

Four API mechanics in one run: a streamed reply timed to its first word, a reply cut off at `max_tokens`, an image Claude reads, and a thinking block that arrives before the text.

## The exam question

A Kestrel service asks Claude for a JSON list of a customer's orders and parses the text of `content[0]`. Some calls crash with a JSON error, others because `content[0]` has no text, yet every call returned HTTP 200. What should the code do?

- **A.** Retry every call that crashes with the same request, unchanged, until the JSON parses or five attempts have failed.
- **B.** Treat HTTP 200 as success, and wrap the parse in a try/except that returns an empty order list when the text won't parse.
- **C.** Check `stop_reason` first and don't parse a `max_tokens` reply as complete; read text from blocks whose type is `text`.
- **D.** Lower `max_tokens` so replies come back faster and the model is less likely to run long and cut the JSON off.

**Answer: C.** `max_tokens` arrives as HTTP 200 and means the JSON was cut off. With thinking on, `content[0]` can be a thinking block: select text by type.

Why A fails: The same limit truncates again, and retrying never fixes the `content[0]` bug. Why B fails: Hides the failure: an empty list looks like a customer with no orders. Why D fails: A lower limit truncates more often, not less.

## What you will see

| | |
|---|---|
| Tempting design | Trust HTTP 200, read `content[0].text`, and parse whatever came back. |
| Right design | Branch on `stop_reason` first, then read text blocks by type; stream whenever someone is waiting. |
| Evidence | Time to first token against total time; a `max_tokens=40` reply refused by the parser and the same request finishing with `end_turn`; Claude reading `K-5003` off `parcel_label.png`, with the content block types in order. |

## Run it

From this folder:

```bash
uv run lab.py --offline          # scripted replies: free, no sign-in
uv run lab.py                    # live: five calls
```

Live runs need `ant auth login` once (see [the labs README](../README.md)). A live run costs about 0.07 US cents on `claude-haiku-5-5`. The lab installs Pillow to draw the label image.

## Steps

1. Run `uv run lab.py --offline` and read the four steps.
2. Step 1 streams a reply and records when the first chunk arrives. Then it sends the same request without streaming. The total time is similar; what the user sees in the meantime is not.
3. Step 2 asks for all eight orders as JSON with `max_tokens=40`. The code reads `stop_reason` before it reads any text, and refuses to parse.
4. Step 3 draws `parcel_label.png` and sends it as an `image` block **before** the question. Open the PNG. Then look at the printed block types: with thinking on, `thinking` comes first.
5. Run it live. Note the time to first token: with thinking on, the model may think before the first text arrives.

## Check yourself

- Where do you read output tokens when streaming? *From the final message (`get_final_message()`), or from `message_delta`, whose usage is cumulative. Don't add up deltas.*
- A stream returned HTTP 200 and then stopped half way. How? *An error event can arrive inside the stream after the 200. Handle errors in the stream, and treat a stream that ends without `message_stop` as incomplete.*

## Change one thing

In step 2, change `max_tokens=3000` to `max_tokens=150` and run it live. Which check fails, and what does the `stop_reason` line say? That is the bug the exam question describes.

## Files

- `lab.py`: the streaming, stop-reason, vision and thinking steps.
- `parcel_label.png`: drawn by the lab on each run.
- `../kit/ccdvf.py`: shared helpers, including `text_of()`, which joins text blocks by type.
