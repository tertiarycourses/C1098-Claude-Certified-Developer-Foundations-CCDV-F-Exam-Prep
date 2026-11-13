# Lab 2.5 · Read a receipt image, then every stop_reason

**Domain 2 · Applications and Integration · Skill 2.3 Claude API Mechanics (6.8%)** · In class · about 15 minutes · Model: `claude-haiku-5-5`

A customer sends a photo of their receipt. You send the image to Claude and get the order fields back as JSON. Then you make four calls that stop in four different ways, and learn to check why a reply ended before you trust it.

## What you will learn

- How to send an image: a base64 `image` block and a `text` block in the same user turn.
- That images are billed as input tokens.
- The four common stop reasons: `end_turn`, `max_tokens`, `stop_sequence` and `tool_use`, and what your code must do for each.

## Files in this folder

| File | What it does |
|---|---|
| `receipt.png` | A Kestrel Outfitters receipt for order K-5005 (the image Claude reads) |
| `vision.py` | Sends the receipt and extracts order id, item, total and date as JSON |
| `stop_reasons.py` | Makes four calls that end with `end_turn`, `max_tokens`, `stop_sequence` and `tool_use` |

## Before you start

Finish the one-time setup in [labs/README.md](../../README.md): `uv` installed, the `.venv` created with the requirements, and your key in `labs/.env`. Then open a terminal in this folder and activate the environment:

```bash
cd labs/domain-2-applications-and-integration/lab-5-vision-and-stop-reasons
source ../../.venv/bin/activate        # Windows PowerShell: ..\..\.venv\Scripts\Activate.ps1
```

## Steps

1. Open `receipt.png` and note the order id and the total. Claude is about to read the same picture.

2. Run the image call with `python vision.py`.

```bash
python vision.py
```

What you should see: the four fields as JSON (K-5005, the sleeping bag, 420.0 SGD, the date), `Check: PASS`, and about 600 input tokens, most of them the image.

3. Open `vision.py` and find the `content` list. The image block comes first, then the instruction. The JSON schema in `output_config` makes the reply valid JSON with exactly these four fields.

4. Run the stop-reason tour with `python stop_reasons.py`.

```bash
python stop_reasons.py
```

What you should see: call 1 ends `end_turn` with three tips; call 2 ends `max_tokens` with a sentence cut off mid-way; call 3 ends `stop_sequence` at `3.` with only two tips; call 4 ends `tool_use` with no text, only a `tool_use` block.

5. Look at call 2 again: HTTP 200, a reply that looks normal, and yet it is incomplete. Only `stop_reason` tells you.

## Run it

```bash
python vision.py
python stop_reasons.py
```

## Change one thing

Take a screenshot of any receipt or order confirmation of your own (crop out card numbers) and run `python vision.py your-file.png`. If the image is a JPEG, change `media_type` to `image/jpeg` first.

## Check yourself

- Your code parses JSON from a reply and sometimes crashes, yet every call returned HTTP 200. What should it check first? *`stop_reason`. A `max_tokens` reply was cut off, so its JSON is incomplete. Branch on it before parsing.*
- What must your code do after a `tool_use` stop? *Run the tool and send a `tool_result` back in the next user turn. The reply isn't finished until Claude ends with `end_turn`.*

## Exam angle

An original exam-style question for this lab, written for this course from the exam guide. It is not a real exam item. Pick an answer before you read on.

A Kestrel service asks Claude for a JSON list of a customer's orders and parses the text of content[0]. Some calls crash with a JSON error, others because content[0] has no text, yet every call returned HTTP 200. What should the code do?

- **A.** Retry every call that crashes with the same request, unchanged, until the JSON parses or five attempts have failed.
- **B.** Treat HTTP 200 as success, and wrap the parse in a try/except that returns an empty order list when the text won't parse.
- **C.** Check stop_reason first and don't parse a max_tokens reply as complete; read text from blocks whose type is text.
- **D.** Lower max_tokens so replies come back faster and the model is less likely to run long and cut the JSON off.

**Answer: C.** max_tokens arrives as HTTP 200 and means the JSON was cut off. With thinking on, content[0] can be a thinking block: select text by type.

Why A fails: The same limit truncates again, and retrying never fixes the content[0] bug. Why B fails: Hides the failure: an empty list looks like a customer with no orders. Why D fails: A lower limit truncates more often, not less.

More practice: the full timed practice exam (53 items, 120 minutes) at https://exams.tertiaryinfotech.com/practice-exams/anthropic/anthropic-ccdv-foundations
