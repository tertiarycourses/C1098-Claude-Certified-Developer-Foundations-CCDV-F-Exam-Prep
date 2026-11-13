# Lab 5.1 · Count tokens before you pay for them

**Domain 5 · Model Selection and Optimization · Skill 5.1 LLM Fundamentals (5.2%)** · In class · about 10 minutes · Model: `claude-haiku-5-5`

You are billed in tokens, not words. You count requests with the free `count_tokens` endpoint, first with curl and then with the SDK, see what a system prompt and a tool definition add, and check a prediction against the bill.

## What you will learn

- How to call `/v1/messages/count_tokens`: the same body as a message, without `max_tokens`, and free.
- That system prompts and tool definitions count as input tokens too.
- Why you can't estimate tokens from words: the ratio changes with the text.
- That output tokens, thinking included, cost five times as much as input tokens on Haiku 5.5.

## Files in this folder

| File | What it does |
|---|---|
| `count.sh` | Counts three requests with curl: a question, the question plus a system prompt, and both plus one tool definition |
| `count_tokens.py` | Counts the question, the policy and all 12 tickets with the SDK, predicts the cost, sends the request and compares the prediction with the billed usage |

## Before you start

Finish the one-time setup in [labs/README.md](../../README.md): `uv` installed, the `.venv` created with the requirements, and your key in `labs/.env`. Then open a terminal in this folder and activate the environment:

```bash
cd labs/domain-5-model-selection-and-optimization/lab-1-count-tokens
source ../../.venv/bin/activate        # Windows PowerShell: ..\..\.venv\Scripts\Activate.ps1
```

On Windows, run the `.sh` scripts in Git Bash or WSL. The Python scripts run in any terminal.

## Steps

1. Run the curl script with `bash count.sh`.

```bash
bash count.sh
```

What you should see: about 15 tokens for the question, about 60 with the system prompt, and about 440 once one tool is defined. A tool adds its schema plus the tool-use instructions Claude receives.

2. Run the SDK version with `python count_tokens.py`.

```bash
python count_tokens.py
```

What you should see: a table of words and tokens for three requests, then "Before sending" with a predicted input count, then the reply and the billed usage.

3. Compare `Billed input` with the prediction. They match: `count_tokens` uses the same tokenizer the request is billed with.

4. Look at the `Tokens per word` column. It moves between about 2 and 3 depending on the text, which is why a word-count estimate can be far off.

5. Look at `Billed output` and the thinking tokens inside it. A one-line answer can still cost hundreds of output tokens when Claude thinks first.

## Run it

```bash
bash count.sh
python count_tokens.py
```

## Change one thing

In `count_tokens.py`, add `output_config={"effort": "low"},` to the `client.messages.create(...)` call and run `python count_tokens.py` again. Input tokens stay the same; thinking and output tokens usually drop, and so does the cost.

## Check yourself

- Does a tool definition you never call still cost tokens? *Yes. Every tool in `tools` is input on every request, used or not.*
- How do you know the input cost before you send a large request? *Call `count_tokens` with the same model, system, tools and messages. It is free and matches the billed input.*

## Exam angle

An original exam-style question for this lab, written for this course from the exam guide. It is not a real exam item. Pick an answer before you read on.

Before Kestrel sends all 12 open tickets and its policy to Claude in one request, the team lead wants the input cost known in advance. A developer suggests estimating it from the word count. What is the better approach?

- **A.** Multiply the word count by 0.75, the usual ratio of tokens to words in English text, and price that.
- **B.** Send the request once and read usage.input_tokens, then use that number for every later request.
- **C.** Call count_tokens with the same model, system and messages: it is free and matches the bill.
- **D.** Count only the user message, since the system prompt and tool definitions are not billed as input.

**Answer: C.** count_tokens uses the billing tokenizer on the exact request, system prompt and tools included, at no cost. Word ratios drift with the text.

Why A fails: On these tickets it is over 2 tokens per word, so the estimate is far too low. Why B fails: Pays for the call it was meant to price, and later requests differ in size. Why D fails: System prompts and tool definitions are input tokens on every request.

More practice: the full timed practice exam (53 items, 120 minutes) at https://exams.tertiaryinfotech.com/practice-exams/anthropic/anthropic-ccdv-foundations
