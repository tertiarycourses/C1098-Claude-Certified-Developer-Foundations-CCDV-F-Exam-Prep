# Lab 6.1 · Give Claude the order record, not a guess

**Domain 6 · Prompt and Context Engineering · Skill 6.1 Context Engineering (3.8%)** · In class · about 10 minutes · Model: `claude-haiku-5-5`

Claude knows nothing about Kestrel's orders or policy unless you put them in the context window. You ask the same customer question twice, once without context and once with the order record and the policy, and compare the answers.

## What you will learn

- Why a model without the facts can only guess, hedge or ask, however good the model is.
- How code looks up the facts and puts them in the prompt: retrieval does not need a vector database when you know the customer id.
- Why each source goes in its own tag (`<policy>`, `<orders>`), with an instruction to answer only from them.
- What context costs: more input tokens, in exchange for a correct answer.

## Files in this folder

| File | What it does |
|---|---|
| `with_context.py` | Asks Arjun's tent question without context, then with his orders and the policy in tags, and checks the second answer |

The data comes from `labs/data/` (`orders.json`, `policy.md`).

## Before you start

Finish the one-time setup in [labs/README.md](../../README.md): `uv` installed, the `.venv` created with the requirements, and your key in `labs/.env`. Then open a terminal in this folder and activate the environment:

```bash
cd labs/domain-6-prompt-and-context-engineering/lab-1-facts-in-context
source ../../.venv/bin/activate        # Windows PowerShell: ..\..\.venv\Scripts\Activate.ps1
```

## Steps

1. Open `with_context.py` and find `QUESTION`: customer C-1002 asks whether the leaking tent can still be refunded.

2. Run the script with `python with_context.py`.

```bash
python with_context.py
```

What you should see: the first answer can't confirm anything and asks for details; the second names order K-5003, the 30-day window and the SGD 200 supervisor rule.

3. Compare the token counts of the two calls. The second call sends about 500 more input tokens: that is the price of the facts.

4. Find where `context` is built. Code filters `orders.json` to this customer, then wraps the orders and the policy in their own tags.

5. Find the last line of the system prompt: "Answer only from the policy and the orders above." It stops Claude filling gaps from general knowledge of how shops usually work.

## Run it

```bash
python with_context.py
```

## Change one thing

In `with_context.py`, change the order filter to `o["customer"] == "C-1001"` (the wrong customer) and run it again. Claude now gets orders that don't include the tent, so it should say the tent order is missing rather than invent one. Context has to be the right context, not just more of it.

## Check yourself

- Claude gives a confident but wrong refund answer about a real order. Is a larger model the fix? *No. The model never saw the order or the policy. Put the facts in context first.*
- Why put the policy and the orders in separate tags? *So Claude can tell the sources apart, and so the instruction "answer only from the policy and the orders" has something precise to point at.*

## Exam angle

An original exam-style question for this lab, written for this course from the exam guide. It is not a real exam item. Pick an answer before you read on.

A Kestrel support assistant answers refund questions about specific orders. No order data is in the prompt, and its answers are fluent, confident and often wrong. The team is weighing fixes. What should it do first?

- **A.** Move to a larger model that knows more about retail refund practice, so its answers about orders become more accurate.
- **B.** Add 'Do not guess. Be accurate about orders.' in capital letters at the top and at the end of the system prompt.
- **C.** Fine-tune a model on last year's support transcripts, so it learns how Kestrel has usually handled refunds.
- **D.** Look up the customer's orders and the policy in code, and put them in the prompt, each in its own tag.

**Answer: D.** The model never saw the order or the policy, so it could only guess. Retrieval puts the facts in context, and tags keep the sources apart.

Why A fails: A bigger model still hasn't seen this customer's order or Kestrel's policy. Why B fails: A warning can't supply missing facts; the model still has nothing to answer from. Why C fails: Old transcripts teach patterns, not today's order status, and cost far more to build.

More practice: the full timed practice exam (53 items, 120 minutes) at https://exams.tertiaryinfotech.com/practice-exams/anthropic/anthropic-ccdv-foundations
