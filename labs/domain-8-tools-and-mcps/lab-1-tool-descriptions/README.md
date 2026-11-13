# Lab 8.1 · Fix the tool description, not the prompt

**Domain 8 · Tools and MCPs · Skill 8.1 Tool Implementation (4.4%)** · In class · about 15 minutes · Model: `claude-haiku-5-5`

Kestrel's assistant has two tools with unhelpful names, `kestrel_lookup` and `kestrel_search`. You send the same four customer messages twice, once with one-line descriptions and once with clear ones, and count how often Claude picks the right tool. The prompt and the tool names never change, only the descriptions.

## What you will learn

- How a tool is defined in the Messages API: `name`, `description` and an `input_schema` (JSON Schema).
- That Claude chooses a tool mainly from its name and description, so a wrong pick is usually a description problem.
- What a good description says: what the tool returns, when to use it, when not to, and the input format.
- How to spot a tool request in a response: a `tool_use` block, with `stop_reason: tool_use`.

## Files in this folder

| File | What it does |
|---|---|
| `tools.py` | Defines two tools, sends four messages, and prints which tool Claude asked for each time, the score out of 4 and the cost. `--vague` swaps in one-line descriptions |

## Before you start

Finish the one-time setup in [labs/README.md](../../README.md): `uv` installed, the `.venv` created with the requirements, and your key in `labs/.env`. Then open a terminal in this folder and activate the environment:

```bash
cd labs/domain-8-tools-and-mcps/lab-1-tool-descriptions
source ../../.venv/bin/activate        # Windows PowerShell: ..\..\.venv\Scripts\Activate.ps1
```

## Steps

1. Open `tools.py` and find `CLEAR` and `VAGUE_TEXT`. Both define the same two tools; only the `description` text differs. Find `TOOLS`: each tool is a dict with `name`, `description` and `input_schema`.

2. Run the vague version with `python tools.py --vague`. Each message is sent with the two tools, and the script reads the first `tool_use` block in the reply.

```bash
python tools.py --vague
```

What you should see: some `MISS` lines, typically the account questions sent to `kestrel_lookup`, and a score below 4 of 4. With "Look up records." and "Search data.", Claude has to guess.

3. Run the clear version with `python tools.py`.

```bash
python tools.py
```

What you should see: `Correct picks: 4 of 4 with clear descriptions` for well under 1 US cent. Nothing changed except the two descriptions.

4. Read the clear description of `kestrel_search` again and find its four parts: what it returns, when to use it, the input format (`C-1001`), and when not to use it ("It does not return orders: use kestrel_lookup for those").

5. Find where the script reads Claude's choice: `next(b.name for b in r.content if b.type == "tool_use")`. Claude doesn't run the tool; it asks for it in a `tool_use` block, and your code would run it and send back a `tool_result` (Lab 1.3 and Lab 8.2 complete that loop).

## Run it

```bash
python tools.py --vague
python tools.py
```

Results can vary a little from run to run. Run each version twice if your vague score happens to be 4 of 4.

## Change one thing

Add a fifth case to `CASES`, such as `("Can you update the email on my account, C-1002?", "kestrel_search")`, and run both versions again. Then try to fix a vague-mode miss by adding "Always pick the right tool" to the system prompt instead of the description. Compare: the clear description fixes the pick for every prompt that uses the tool, while a prompt line only helps this one prompt.

## Check yourself

- Claude keeps calling the customer tool when asked about orders. Where do you look first? *The tool descriptions: say what each tool returns, when to use it and when not to. That is the main input Claude uses to choose.*
- What should a tool do when its input is wrong, such as a mistyped order id? *Return a `tool_result` with `is_error: true` and a message that says how to recover, instead of raising an exception that ends the loop. Lab 8.2 shows it.*

## Exam angle

An original exam-style question for this lab, written for this course from the exam guide. It is not a real exam item. Pick an answer before you read on.

Kestrel's agent has two tools, kestrel_lookup ('Look up records.') and kestrel_search ('Search data.'). It often searches customers when asked about an order, and a mistyped order id raises an exception that crashes the loop. Which change fixes both problems?

- **A.** Add a small router model that reads each request and picks kestrel_lookup or kestrel_search before Claude makes the call.
- **B.** Force tool_choice to the right tool on each request, and restart the agent loop automatically whenever an exception crashes it.
- **C.** Rewrite both descriptions to say what each covers and when not to use it; return failures as is_error results.
- **D.** Remove both tools and describe the customer and order data in the system prompt, so Claude answers without calling anything.

**Answer: C.** Descriptions are the main thing Claude uses to choose a tool, and an is_error tool result keeps the loop alive and tells Claude how to recover.

Why A fails: Adds a model and a failure point around a description problem, and does nothing about the crash. Why B fails: Needs the answer in advance, returns a 400 on Opus 5.5, Sonnet 5.5 and Fable 5.x, and a restart doesn't fix the crash. Why D fails: Removes live data access; the model can't look anything up.

More practice: the full timed practice exam (53 items, 120 minutes) at https://exams.tertiaryinfotech.com/practice-exams/anthropic/anthropic-ccdv-foundations
