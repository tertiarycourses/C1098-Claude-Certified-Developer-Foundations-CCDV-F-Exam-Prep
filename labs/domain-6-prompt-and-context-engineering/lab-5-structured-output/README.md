# Lab 6.5 · JSON by schema, then the business-rule check

**Domain 6 · Prompt and Context Engineering · Skill 6.3 Output Handling (2.6%)** · In class · about 15 minutes · Model: `claude-haiku-5-5`

You extract a refund request from five tickets as JSON, with a schema the API enforces. Every reply parses. Then code checks each request against the order data and the policy, and stops the ones that are well formed but wrong.

## What you will learn

- Structured outputs: `output_config.format` with a JSON schema guarantees the reply's shape.
- Why you check `stop_reason` before you parse.
- The difference between a valid shape and a valid request: the order must exist and belong to the customer, the amount must fit the order, the window and the SGD 200 limit.
- Where business rules live: in code, after the call.

## Files in this folder

| File | What it does |
|---|---|
| `structured.py` | Extracts `order_id`, `amount`, `action` and `reason` from five tickets with a JSON schema, then checks each one and prints the decision |

## Before you start

Finish the one-time setup in [labs/README.md](../../README.md): `uv` installed, the `.venv` created with the requirements, and your key in `labs/.env`. Then open a terminal in this folder and activate the environment:

```bash
cd labs/domain-6-prompt-and-context-engineering/lab-5-structured-output
source ../../.venv/bin/activate        # Windows PowerShell: ..\..\.venv\Scripts\Activate.ps1
```

## Steps

1. Open `structured.py` and read `SCHEMA`. `required`, the `enum` on `action` and `additionalProperties: false` fix the shape of every reply.

2. Find `output_config={"format": {"type": "json_schema", ...}}` in `extract()`. The API, not the prompt, enforces the schema.

3. Run the script with `python structured.py`.

```bash
python structured.py
```

What you should see: five rows of schema-valid JSON. Only T-201 is refunded. T-206 is escalated (above SGD 200), T-204 is outside the 30-day window, T-208 asked for a replacement, and T-299 names an order that belongs to another customer.

4. Find `check()`. Each rule is one line of code: the order exists, it belongs to the customer, the amount fits, the window and the agent limit.

5. Look at T-299. Its JSON is perfect, and refunding it would pay the wrong customer. A schema can't know who owns an order.

## Run it

```bash
python structured.py
```

## Change one thing

Change `LIMIT = 200.0` to `LIMIT = 700.0` and run it again. T-206 is now refunded: the business decision changed and the schema didn't. Set it back to 200.

## Check yourself

- Every reply matches the schema. Can the code act on it straight away? *No. The schema guarantees shape, not truth. Check the order, owner, amount, window and limit first.*
- What do you check before `json.loads`? *`stop_reason`. A reply cut off at `max_tokens` is not a complete object.*

## Exam angle

An original exam-style question for this lab, written for this course from the exam guide. It is not a real exam item. Pick an answer before you read on.

Kestrel uses structured outputs to extract refund requests from tickets as JSON, and the code refunds whatever the JSON says. Every response matches the schema, yet one refund went to an order owned by another customer. What fixes this?

- **A.** Switch from structured outputs to a strict tool definition, so the API validates the content of each field before the code acts.
- **B.** Make the schema stricter, with more required fields, an enum for the refund reason and a regex that every order id must match.
- **C.** Ask Claude to add a confidence score to the JSON, and refund automatically only when it reports a confidence above 0.9.
- **D.** Before acting, check the order exists, belongs to the ticket's customer, fits the amount and policy; escalate any failure.

**Answer: D.** A schema guarantees shape, not truth. Checking the claim against order data and policy is what stops a wrong refund.

Why A fails: Strict tools also guarantee shape only, not that the content is true. Why B fails: A stricter shape still accepts a well-formed wrong order id. Why C fails: A self-reported confidence is not calibrated and not a check.

More practice: the full timed practice exam (53 items, 120 minutes) at https://exams.tertiaryinfotech.com/practice-exams/anthropic/anthropic-ccdv-foundations
