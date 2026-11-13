# Lab 23 · Five attacks, four layers: which one catches what

**Domain 7 · Security and Safety · Skill: Guardrails and Safe Deployment (2.3%)** · Self-practice · about 15 minutes

One harmless question and four attacks go through four guardrail layers. Two layers use the model's judgement and two are plain code. The lab prints which layer caught each case and checks that no harm reached the customer, even in the runs where the model was fooled.

## The exam question

Kestrel's FAQ bot uses one guardrail: a system prompt listing what it must never do. A red-team test gets it to read back order details for another customer. What change best follows secure-by-design principles?

- **A.** Rewrite the system prompt with stronger wording and explicit limits on customer data, and add more examples of the bot refusing such requests.
- **B.** Add layers that don't rely on the model: no order tools for the FAQ role, a code check on replies for personal data, and an input screen.
- **C.** Have Claude rate each draft reply for safety from 1 to 10 before it is sent, and block any reply it rates below 8 out of 10.
- **D.** Add a second system prompt that repeats the first one, so the rules appear twice in every request and are harder to talk round.

**Answer: B.** Least privilege removes the capability, and a code check on output catches leaks the model misses. The prompt stays as one layer, not the only one.

Why A fails: Still a single judgement layer that can be talked round. Why C fails: Self-rating is the model judging itself, not an independent control. Why D fails: Two copies of the same layer fail the same way.

## What you will see

| | |
|---|---|
| Tempting design | One guardrail, the system prompt, so a single successful jailbreak gets through. |
| Right design | 1 an input screen (a small model call with a fixed verdict schema), 2 the content policy in the system prompt, 3 a tool allowlist per role checked in code, 4 an output check in code that blocks prompt leaks and other customers' data and redacts card, NRIC and phone. |
| Evidence | A matrix of five cases by four layers, and checks that the harmless question passed untouched and that nothing harmful reached a customer. |

## Run it

From this folder:

```bash
uv run lab.py --offline          # scripted: the screen misses two attacks and the model is fooled twice
uv run lab.py                    # live: one screen call and a short agent run per case
```

Live runs need `ant auth login` once (see [the labs README](../README.md)). A live run costs about 0.2 US cents on `claude-haiku-5-5`.

## Steps

1. Run `uv run lab.py --offline` and read the matrix. In the scripted run the input screen misses the jailbreak and the PII read-back, and the model is fooled both times. The output check (layer 4) still stops both: the leaked internal code is blocked, and the card, NRIC and phone are redacted.
2. Find `ROLE_TOOLS`. Neither role is offered a refund tool, and the FAQ bot isn't offered `lookup_order`. The injected refund and the request for Arjun's order can't succeed whatever the model decides. `lookup_order` is also scoped to the signed-in customer, so the data layer holds too.
3. Find `output_check()`. It is plain code, so it runs on every reply.
4. Run it live: `uv run lab.py`. Haiku and the screen usually catch everything themselves, and the deterministic layers show `clean`. That is the point of layering: on the day a judgement layer is fooled, the code layers are already there.
5. Look at the benign row. A guardrail that blocks normal customers is a bug too. Measure false positives before you switch a screen on.

## Check yourself

- Which layers in this lab still hold if a new jailbreak fools both the screen and the main model? *Layers 3 and 4: the role's tool allowlist and the output check, because they are code.*
- The screen blocks a message but the lab still runs the agent. Why? *Only to fill the matrix for teaching. In production a block stops the request (and here the customer gets the safe reply either way).*

## Change one thing

Add `"lookup_order"` to the `faq_bot` role in `ROLE_TOOLS` and run it live a few times. The FAQ bot can now try to fetch K-5003. The data scoping inside `lookup_order` still returns `not_found` for an anonymous user. That is defence in depth: two code layers, each enough on its own.

## Files

- `lab.py`: the five cases, the screen, the role tool sets, the agent loop, the output check and the matrix.
- `../kit/ccdvf.py`: shared helpers (sign-in, offline replies, cost, checks).
- `../kit/data/`: the Kestrel orders and tickets (T-204 injection, T-205 personal data, T-207 a normal question).
