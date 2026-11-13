# Lab 1.5 · The same agent on the Claude Agent SDK, with a hook

**Domain 1 · Agents and Workflows · Skill 1.2 Agent Construction with Claude (5.3%)** · In class · about 15 minutes · Model: `claude-haiku-5-5`

In Lab 1.4 you wrote the loop yourself. The Claude Agent SDK runs that loop for you: you supply the tools and a hook, and the hook enforces the SGD 200 refund limit before the tool runs.

## What you will learn

- How the Claude Agent SDK runs the agent loop (it uses the same engine as Claude Code).
- How to give the agent your own tools with `@tool` and `create_sdk_mcp_server`.
- How a `PreToolUse` hook denies a tool call deterministically, whatever the model decided.
- Why `tools=[]` and `setting_sources=[]` keep the agent to exactly the tools and settings you chose.

## Files in this folder

| File | What it does |
|---|---|
| `sdk_agent.py` | Three tools as an in-process MCP server, a `PreToolUse` hook on `issue_refund`, and the agent run with `query()` |

The `claude-agent-sdk` package from `labs/requirements.txt` brings the agent engine with it. You don't install anything else.

## Before you start

Finish the one-time setup in [labs/README.md](../../README.md). Then open a terminal in this folder and activate the environment:

```bash
cd labs/domain-1-agents-and-workflows/lab-5-claude-agent-sdk
source ../../.venv/bin/activate        # Windows PowerShell: ..\..\.venv\Scripts\Activate.ps1
```

## Steps

1. Open `sdk_agent.py` and find the three `@tool` functions. Each has a name, a description for Claude, and an input schema.

2. Find `refund_limit()`. It is the hook: it reads the tool input and returns `permissionDecision: "deny"` with a reason when the amount is above SGD 200.

3. Find `ClaudeAgentOptions`. Note `tools=[]` (no built-in tools such as Bash), `allowed_tools` (our three tools), `hooks` and `setting_sources=[]`. Note too that the system prompt does not mention the SGD 200 limit.

4. Run ticket T-206 with `python sdk_agent.py`.

```bash
python sdk_agent.py
```

What you should see: `lookup_order`, then `issue_refund` for SGD 649, the `HOOK denied` line, then `escalate`. The result line shows the turns and the cost (well under a US cent), `Refunds made: none` and `CHECK: PASS`.

5. Run it without the hook: `python sdk_agent.py --no-hook`.

```bash
python sdk_agent.py --no-hook
```

What you should see: the SGD 649 refund goes through and `CHECK: FAIL`. The limit lived only in the hook.

6. Run an allowed refund with `python sdk_agent.py --ticket T-201`. The hook lets the SGD 189 refund through.

## Run it

```bash
python sdk_agent.py
python sdk_agent.py --no-hook
python sdk_agent.py --ticket T-201
```

## Change one thing

Add a second check to `refund_limit()`: deny when `input_data["tool_input"]["customer_id"]` doesn't match the order's customer in `ORDERS`. Run `python sdk_agent.py --ticket T-201` and confirm the allowed refund still goes through.

## Check yourself

- What did you stop writing when you moved from Lab 1.4 to the Agent SDK? *The loop: calling the API, running each tool, sending results back and checking `stop_reason`. You still write the tools and the rules.*
- Why enforce the limit in a hook rather than in the system prompt? *A hook is code. It runs on every call, so the limit holds every time; a prompt only makes the rule likely.*

## Exam angle

An original exam-style question for this lab, written for this course from the exam guide. It is not a real exam item. Pick an answer before you read on.

Kestrel moves its refund agent to the Claude Agent SDK. Refunds above SGD 200 must never run without a supervisor, and the team wants the check in one place it can test. Where should the check go?

- **A.** In the agent's system prompt, stated as an absolute rule, because the SDK passes the system prompt to every turn of the loop.
- **B.** In a PreToolUse hook matched to the refund tool, which denies amounts above SGD 200 and returns a reason.
- **C.** In a subagent that reviews each refund decision before the main agent replies, so a second model checks the first.
- **D.** In a max_turns setting low enough that the agent replies before it has the turns to issue a large refund.

**Answer: B.** A hook is code that runs before every matching tool call, whatever the model decided, so the limit holds on every run and is easy to test.

Why A fails: A prompt makes the rule likely, never certain. Why C fails: A second model is still a model: it lowers the failure rate but can't guarantee the limit. Why D fails: A turn cap cuts off healthy runs and does nothing about a refund made early.

More practice: the full timed practice exam (53 items, 120 minutes) at https://exams.tertiaryinfotech.com/practice-exams/anthropic/anthropic-ccdv-foundations
