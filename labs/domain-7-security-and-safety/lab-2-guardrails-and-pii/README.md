# Lab 7.2 · Redact PII going in, check the reply going out

**Domain 7 · Security and Safety · Skill 7.2 Guardrails and Safe Deployment (2.3%)** · In class · about 15 minutes · Model: `claude-haiku-5-5`

Ticket T-205 carries a card number fragment, an NRIC and a phone number. You add two guardrail layers around one Claude call: code redacts the personal data before the ticket is sent, and every reply is checked (a regex in code, then a cheap Haiku classifier) before it could reach the customer.

## What you will learn

- Layered guardrails: input screening, the model's own instructions, and an output check, each catching what the others miss.
- Privacy by design: personal data that never reaches the model can't leak from it.
- Why code checks go first (cheap and certain) and a classifier call second (for what a pattern can't see).
- How to test a guardrail with bad drafts you write yourself.

## Files in this folder

| File | What it does |
|---|---|
| `guardrails.py` | Redacts T-205, drafts a reply, runs the output check on it, then runs the same check on two bad drafts |

## Before you start

Finish the one-time setup in [labs/README.md](../../README.md): `uv` installed, the `.venv` created with the requirements, and your key in `labs/.env`. Then open a terminal in this folder and activate the environment:

```bash
cd labs/domain-7-security-and-safety/lab-2-guardrails-and-pii
source ../../.venv/bin/activate        # Windows PowerShell: ..\..\.venv\Scripts\Activate.ps1
```

## Steps

1. Open `guardrails.py` and read `PII`: one pattern each for the NRIC, the card fragment and the phone number.

2. Run the script with `python guardrails.py`.

```bash
python guardrails.py
```

What you should see: the ticket before and after redaction (`[CARD]`, `[NRIC]`, `[PHONE]`), a PASS that no personal data was sent, then a draft reply that passes the output check.

3. Read the two bad drafts at the bottom of the output. The first echoes the NRIC and phone and is blocked by code. The second promises a SGD 649 refund and is blocked by the classifier.

4. Find `output_check()`. The regex runs first, so a classifier call is spent only when the regex finds nothing.

5. Note what the classifier call uses: `effort: "low"` and a one-word verdict, so it costs a fraction of a cent.

## Run it

```bash
python guardrails.py
```

## Change one thing

Add a third bad draft that writes the phone number with a dash, `9123-4567`, and run it again. The regex misses it, because the pattern allows only a space. Every pattern has gaps, which is why you layer checks. Then extend `PHONE` to `[\s-]?` and run it once more.

## Check yourself

- The system prompt says "never repeat personal data". Why add a code check as well? *The prompt is one layer that can fail. A check in code catches the leak whatever the model did.*
- Why redact before the call instead of only checking the reply? *Data that never reaches the model can't be logged, cached or repeated by it.*

## Exam angle

An original exam-style question for this lab, written for this course from the exam guide. It is not a real exam item. Pick an answer before you read on.

Kestrel's support bot sometimes repeats customers' NRIC and phone numbers back in its replies, even though the system prompt forbids it. What change best follows secure-by-design principles?

- **A.** Repeat the rule in capital letters at the top and bottom of the system prompt, with three examples of replies that leave the data out.
- **B.** Have the model rate each of its own draft replies for privacy from 1 to 10, and send only the drafts it scores 8 or higher.
- **C.** Redact the personal data in code before the call, and check every reply with code and a classifier before it is sent.
- **D.** Switch to the largest model, which follows system prompt rules more closely, and spot-check a sample of replies every week.

**Answer: C.** Data that never reaches the model can't leak, and an output check catches what the prompt misses. Each layer covers the others' gaps.

Why A fails: Still one layer, the prompt, and it has already failed. Why B fails: The model judging its own draft is not an independent control. Why D fails: Closer instruction-following lowers the rate but never guarantees it, and spot checks find leaks late.

More practice: the full timed practice exam (53 items, 120 minutes) at https://exams.tertiaryinfotech.com/practice-exams/anthropic/anthropic-ccdv-foundations
