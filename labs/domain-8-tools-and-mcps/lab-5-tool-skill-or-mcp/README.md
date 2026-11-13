# Lab 8.5 · Built-in tool, custom tool, Skill or MCP server?

**Domain 8 · Tools and MCPs · Skill 8.3 Agentic Customization (4.1%)** · Self-practice · about 10 minutes · Model: `claude-haiku-5-5`

Claude can get the same fact in several ways. You ask one question twice through the Claude Agent SDK: once with Claude Code's built-in file tools pointed at the Kestrel data, once with a small custom tool. Then you use a decision table to choose between a built-in tool, a custom tool, a Skill and an MCP server.

## What you will learn

- Built-in tools (Read, Grep, Glob, Bash...) need no code from you, but Claude explores raw data and sees whatever matches.
- A custom tool takes a few lines of code and returns exactly what you decide, in fewer tokens.
- When a Skill or an MCP server fits better than either of them.
- How to compare designs by evidence: tool calls, turns, input tokens and cost.

## Files in this folder

| File | What it does |
|---|---|
| `compare.py` | Asks the same question two ways with the Claude Agent SDK: built-in `Read`/`Grep`/`Glob` on `labs/data`, then a custom `get_order` tool. Prints each tool call, the answer, the turns, input tokens and cost |

## Before you start

Finish the one-time setup in [labs/README.md](../../README.md): `uv` installed, the `.venv` created with the requirements, and your key in `labs/.env`. Then open a terminal in this folder and activate the environment:

```bash
cd labs/domain-8-tools-and-mcps/lab-5-tool-skill-or-mcp
source ../../.venv/bin/activate        # Windows PowerShell: ..\..\.venv\Scripts\Activate.ps1
```

## Steps

1. Open `compare.py` and find `WAYS`. The first option gives Claude the built-in tools `Read`, `Grep` and `Glob`, with `cwd` set to `labs/data`. The second gives it no built-in tools (`tools=[]`) and one custom tool, `get_order`.

2. Find `@tool("get_order", ...)`. A custom tool in the Agent SDK is a Python function, served to Claude by an in-process MCP server (`create_sdk_mcp_server`), so it runs inside your program.

3. Run it with `python compare.py`.

```bash
python compare.py
```

What you should see: for the built-in tools, a `Grep(pattern=K-5005, ...)` call and the answer; for the custom tool, `mcp__kestrel__get_order(order_id=K-5005)` and the same answer, with fewer input tokens (about a third). Both cost well under 1 US cent.

4. Read the built-in answer closely. Grep matched every file that mentions K-5005, including `tickets.jsonl`, so Claude also read ticket T-204, which hides a prompt injection. It may even mention it. File tools give Claude whatever the files contain; the custom tool returns only the order.

5. Ask a question the custom tool can't answer with `python compare.py "Which orders are still in transit?"`. The built-in tools manage it by reading `orders.json`; the custom tool only fetches one order by id, so Claude has to say so or guess ids. Flexibility is the built-in tools' strength.

6. Read the decision table below and pick a design for each Kestrel need in "Change one thing".

## Decision table

| Choose | When | Kestrel example |
|---|---|---|
| Built-in tool | Claude Code or the Agent SDK already has it: files, search, shell, web | Read a log file; grep the codebase |
| Custom tool | One application needs a specific action or lookup, with your validation and permissions in code | `get_order` in your support app; `issue_refund` behind a gate |
| Skill | Claude needs know-how, not new access: a procedure, a checklist, a house style. It loads only when relevant | The 15-step refund-denial reply procedure |
| MCP server | Several applications or hosts need the same system access, maintained in one place | One inventory server for Claude Code, the Agent SDK and the support app (Labs 8.3 and 8.4) |

Start with the smallest thing that works: built-in first, then a Skill for know-how, a custom tool for one app, and an MCP server only when access is shared.

## Run it

```bash
python compare.py
python compare.py "Which orders are still in transit?"
```

## Change one thing

Pick a design from the table for each need, then check your reasoning: (1) agents must follow a tone and policy checklist when denying refunds; (2) Claude Code, the website chatbot and a Slack bot all need live stock levels; (3) one internal app needs to create a return label through your shipping provider; (4) Claude must find which source file defines `REFUND_LIMIT`. *(Skill; MCP server; custom tool; built-in Grep.)*

## Check yourself

- The knowledge is a procedure and needs no new system access. What do you build? *A Skill. Its short description is always loaded; the full procedure loads only when the task needs it.*
- Why did the custom tool use fewer tokens than Grep? *It returned one order as JSON. Grep returned every matching line from every file, and Claude had to read them all.*

## Exam angle

An original exam-style question for this lab, written for this course from the exam guide. It is not a real exam item. Pick an answer before you read on.

Kestrel has a 15-step procedure for writing refund-denial replies: tone, which policy rule to cite, and which personal data never to repeat. It needs no new system access, and agents use it a few times a day. What should the team build?

- **A.** A local MCP server that returns the full 15-step procedure as a tool result whenever an agent asks for it.
- **B.** A Skill: a SKILL.md whose description says when to use it, with the 15-step checklist in a referenced file.
- **C.** A custom tool named write_denial_reply that takes the ticket and returns a reply that follows the procedure.
- **D.** Paste the full 15-step procedure into every agent's system prompt, so the rules are always in front of the model.

**Answer: B.** The gap is know-how, not access. A Skill costs a few dozen tokens until it's needed, then loads its body and any referenced file.

Why A fails: A server to deliver text: deployment with no new access gained. Why C fails: Squeezes a long procedure into a tool. Why D fails: Pays for the whole procedure on every request, including those that never deny a refund.

More practice: the full timed practice exam (53 items, 120 minutes) at https://exams.tertiaryinfotech.com/practice-exams/anthropic/anthropic-ccdv-foundations
