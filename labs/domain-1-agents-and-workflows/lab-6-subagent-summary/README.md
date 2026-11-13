# Lab 1.6 · A subagent reads the history, the lead gets a summary

**Domain 1 · Agents and Workflows · Skill 1.3 Agent Patterns and Frameworks (4.9%)** · Self-practice · about 15 minutes · Model: `claude-haiku-5-5`

A lead agent needs a customer's history to answer three questions, but the raw history is mostly courier-scan noise. You compare two designs: the lead reads everything itself, or a subagent reads it in its own context and hands back a short summary.

## What you will learn

- Context isolation: a subagent's noisy reading never enters the lead's conversation.
- Why raw history in the lead's conversation is paid for again on every later turn.
- How to measure the difference from `usage.input_tokens`.
- What a subagent costs: one extra call, which reads the raw history once.

## Files in this folder

| File | What it does |
|---|---|
| `subagent.py` | Builds one customer's raw history (orders, tickets, 25 courier scans per order), then runs design A (lead reads it) and design B (subagent summary) and compares tokens and cost |

## Before you start

Finish the one-time setup in [labs/README.md](../../README.md). Then open a terminal in this folder and activate the environment:

```bash
cd labs/domain-1-agents-and-workflows/lab-6-subagent-summary
source ../../.venv/bin/activate        # Windows PowerShell: ..\..\.venv\Scripts\Activate.ps1
```

## Steps

1. Open `subagent.py` and find `raw_history()`. It returns the customer's orders and tickets plus 25 courier scans per order: real data, mostly noise.

2. Find `lead()`. It asks three questions in one conversation, so whatever went into the first message is sent again on turns 2 and 3.

3. Run both designs for customer C-1001 with `python subagent.py`.

```bash
python subagent.py
```

What you should see: the same three answers from both designs, then a line comparing the lead's input tokens. Design B uses far fewer (about 85% fewer in testing).

4. Read the subagent summary line. The subagent kept the orders and tickets and dropped the scans, because its system prompt told it what the lead needs.

5. Compare the total cost line. Design B pays for one extra call, but the lead no longer re-reads the raw history on every turn.

6. Run another customer with `python subagent.py --customer C-1004`.

## Run it

```bash
python subagent.py
python subagent.py --customer C-1004
```

## Change one thing

In `raw_history()`, change `range(25)` to `range(100)` and run again. Design A's input tokens grow with every scan; design B's lead hardly changes, because only the summary reaches it.

## Check yourself

- What does a subagent fix, and what doesn't it fix? *It keeps noisy reading out of the main context (context isolation). It doesn't make the reading smarter, and it adds a call.*
- Why does the gap between the designs grow with each question? *The raw history sits in the lead's conversation, and the whole conversation is sent on every turn.*

## Exam angle

An original exam-style question for this lab, written for this course from the exam guide. It is not a real exam item. Pick an answer before you read on.

A support agent must answer 'Has this customer had problems before?' by reading every past ticket and order for the customer. The raw history fills the agent's context and later answers in the same session get worse. Which change fixes the cause?

- **A.** Let a subagent read the raw history in its own context and return a short summary to the main agent.
- **B.** Move to a model with a 1M-token context window, so the full history fits beside the conversation and nothing is dropped.
- **C.** Put the full history in the system prompt with cache_control, so later turns read it from cache at a tenth of the price.
- **D.** Add a system prompt rule telling the agent to ignore history older than 90 days and focus on tickets relevant to the question.

**Answer: A.** Context isolation: the noisy reading happens in the subagent's own window, and only a short summary enters the main thread.

Why B fails: Delays the problem; a bigger window full of noise still degrades answers and costs more. Why C fails: Caching cuts cost, not the noise the model has to read. Why D fails: The noise is still in context; a prompt can't remove it.

More practice: the full timed practice exam (53 items, 120 minutes) at https://exams.tertiaryinfotech.com/practice-exams/anthropic/anthropic-ccdv-foundations
