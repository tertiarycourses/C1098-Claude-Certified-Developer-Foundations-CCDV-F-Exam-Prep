# Lab 21 · Valid JSON is not a valid refund

**Domain 6 · Prompt and Context Engineering · Skill: Output Handling (2.6%)** · In class · about 15 minutes

Claude extracts refund requests from six tickets with structured outputs, so every response is valid JSON. Two customers state facts that are wrong. You compare a consumer that acts on whatever the JSON says with one that checks `stop_reason`, parses defensively and verifies each claim against the order data and the policy.

## The exam question

Kestrel uses structured outputs to extract refund requests from tickets as JSON, and the code refunds whatever the JSON says. Every response matches the schema, yet one refund went to an order owned by another customer. What fixes this?

- **A.** Before acting, check the order exists, belongs to the ticket's customer, matches the amount and fits policy; escalate any failure.
- **B.** Make the schema stricter, with more required fields, an enum for the refund reason and a regex that every order id must match.
- **C.** Ask Claude to add a confidence score to the JSON, and refund automatically only when it reports a confidence above 0.9.
- **D.** Switch from structured outputs to a strict tool definition, so the API validates the content of each field before the code acts.

**Answer: A.** A schema guarantees shape, not truth. Checking the claim against order data and policy is what stops a wrong refund.

Why B fails: A stricter shape still accepts a well-formed wrong order id. Why C fails: A self-reported confidence is not calibrated and not a check. Why D fails: Strict tools also guarantee shape only, not that the content is true.

## What you will see

| | |
|---|---|
| Tempting design | The JSON matched the schema, so the naive consumer refunds whatever it says. |
| Right design | Check `stop_reason` first, parse the text block with `json.loads`, re-check the shape, then verify the meaning: order exists, belongs to this customer, delivered, inside the window, amount matches, within SGD 200, and the quoted sentence really is in the ticket. |
| Evidence | For each of six tickets: what the naive consumer would do and what the validated one does, with reasons. Then six hand-made bad outputs (cut off, refusal, broken JSON, wrong enum, invented order, invented quote), each rejected with the right reason. |

## Run it

From this folder:

```bash
uv run lab.py --offline          # scripted replies: free, no sign-in
uv run lab.py                    # live: six extraction calls
```

Live runs need `ant auth login` once (see [the labs README](../README.md)). A live run costs about 0.05 US cents on `claude-haiku-5-5`.

## Steps

1. Open `claims.jsonl`. X-301 asks for SGD 259 on order K-5006, which is another customer's SGD 49 headlamp. X-302 asks for SGD 99 on a SGD 79 base layer delivered 72 days ago. Both are written with complete confidence.
2. Run `uv run lab.py --offline`. For every ticket, compare the `naive:` and `validated:` lines.
3. Read `parse()` in `lab.py`. It checks `stop_reason` before anything else, because on `refusal` or `max_tokens` the schema guarantee doesn't hold. It reads the text block with `K.text_of`, never `content[0]`, which may be a thinking block.
4. Read `check_meaning()`. None of these checks can live in a JSON schema: they need your order data, today's date and your policy.
5. Run it live: `uv run lab.py`. Claude copies the customers' claims faithfully. That is correct extraction, and exactly why the claims need checking.

## Check yourself

- Structured outputs are on. Why does `parse()` still check the shape? *On a refusal or a cut-off the output may not match the schema, and the same function handles responses from code paths that don't use a schema.*
- What catches X-301: the schema, the model, or your code? *Your code. The JSON is valid and Claude extracted what the customer wrote. Only the lookup shows the order belongs to someone else.*

## Change one thing

In `SYSTEM`, replace the four bullet points with one vague line: "Extract the order id and amount." Run it live. Some ids come back `null` and some requests come back as `other`, yet every response is still valid JSON. The validator stops each one, but a clearer extraction prompt is what gets the good refund through.

## Files

- `lab.py`: the schema, the extraction call, `parse()`, `check_meaning()`, and the naive and validated consumers.
- `claims.jsonl`: two tickets with false claims (wrong order, wrong amount).
- `../kit/ccdvf.py`: shared helpers (sign-in, offline replies, cost, checks).
- `../kit/data/`: the Kestrel customers, orders, tickets and policy.
