# Lab 8.4 · Plug your MCP server into Claude Code and the Agent SDK

**Domain 8 · Tools and MCPs · Skill 8.2 MCP Server Development (2.1%)** · In class · about 15 minutes · Model: `claude-haiku-5-5`

The server you built in Lab 8.3 is now used by Claude, unchanged, from two hosts: the Claude Agent SDK in Python and Claude Code in headless mode. Each host starts the server as a subprocess, discovers its tools, and lets Claude decide when to call them.

## What you will learn

- How a host connects to a local MCP server over stdio: a command and its arguments, in code or in an `mcp.json` file.
- How MCP tools are named inside Claude Code and the Agent SDK: `mcp__<server>__<tool>`, for example `mcp__kestrel__check_stock`.
- How to allow exactly the tools a run needs (`allowed_tools` / `--allowedTools`) and switch off the built-in tools.
- That one server serves every host: you wrote it once, and nothing in it changes between hosts.

## Files in this folder

| File | What it does |
|---|---|
| `agent_with_mcp.py` | The Claude Agent SDK starts `../lab-3-build-an-mcp-server/server.py`, then Claude answers a customer question using its tools. Prints each tool call, each result and the cost |
| `mcp.json` | The MCP configuration Claude Code reads: server name `kestrel`, the command `python` and the path to `server.py` |
| `run_claude_code.sh` | Runs Claude Code headless (`claude -p`) with `mcp.json`, allows the three kestrel tools, and prints the answer and cost |

## Before you start

Finish the one-time setup in [labs/README.md](../../README.md): `uv` installed, the `.venv` created with the requirements, and your key in `labs/.env`. Do Lab 8.3 first: this lab uses its server. For `run_claude_code.sh` you also need Claude Code installed (`claude --version`). Open a terminal in this folder and activate the environment:

```bash
cd labs/domain-8-tools-and-mcps/lab-4-mcp-with-claude
source ../../.venv/bin/activate        # Windows PowerShell: ..\..\.venv\Scripts\Activate.ps1
```

On Windows, run the `.sh` scripts in Git Bash or WSL. The Python scripts run in any terminal.

## Steps

1. Open `agent_with_mcp.py` and find `mcp_servers={"kestrel": {"type": "stdio", "command": sys.executable, "args": [str(SERVER)]}}`. That is the whole connection: how to start the server, nothing else.

2. Find `tools=[]` and `allowed_tools=[...]`. The first switches off Claude Code's built-in tools (Bash, Read, Edit), so Claude can only use your server; the second lets those three MCP tools run without asking for permission. `setting_sources=[]` stops the SDK loading any CLAUDE.md or settings from your machine.

3. Run the Agent SDK version with `python agent_with_mcp.py`.

```bash
python agent_with_mcp.py
```

What you should see: `TOOL CALL mcp__kestrel__check_stock {'sku': 'TENT-2P'}` and `mcp__kestrel__lookup_order {'order_id': 'K-5003'}`, their results from your server, Claude's answer (4 tents in Singapore, the order delivered on 5 November), the cost (well under 1 US cent) and a `PASS` check.

4. Notice that Claude found the SKU `TENT-2P` from the words "2-person tent". It read your tool descriptions and, if needed, called `list_products`. Descriptions are how Claude chooses tools.

5. Ask about a product that doesn't exist with `python agent_with_mcp.py "Is the TENT-3P in stock?"`. Watch for a `TOOL RESULT (is_error)` with your "Call list_products" message, and Claude recovering by listing the products.

6. Open `mcp.json`. It is the same connection as step 1 in the format Claude Code reads. In a real project this file is `.mcp.json` at the project root, shared through Git, or you add a server with `claude mcp add`.

7. Run Claude Code headless with `bash run_claude_code.sh`. It passes `--mcp-config mcp.json --strict-mcp-config` (only this server), the three allowed tools, and `--model claude-haiku-5-5`.

```bash
bash run_claude_code.sh
```

What you should see: the same answer from Claude Code, the number of turns and the cost (about 1 US cent), with the full JSON result saved in `out/result.json`.

## Run it

```bash
python agent_with_mcp.py
python agent_with_mcp.py "Is the TENT-3P in stock?"
bash run_claude_code.sh
```

## Change one thing

In `agent_with_mcp.py`, remove `"mcp__kestrel__lookup_order"` from `allowed_tools` and run it again. Claude can still see the tool, but the permission check denies the call, so the order part of the answer is missing or Claude says it couldn't look it up. Allowed tools are an allowlist you control in code, not a suggestion in the prompt. Put it back afterwards.

## Check yourself

- What does Claude Code need to use a local MCP server? *The command that starts it (here `python ../lab-3-build-an-mcp-server/server.py`), from `.mcp.json`, `--mcp-config` or `claude mcp add`. It starts the server over stdio and discovers the tools itself.*
- Can the Messages API's MCP connector call this server? *No. The connector reaches servers over HTTP and supports tool calls only, so a local stdio server needs a host like Claude Code, the Agent SDK or your own MCP client.*

## Exam angle

An original exam-style question for this lab, written for this course from the exam guide. It is not a real exam item. Pick an answer before you read on.

A developer built a local stdio MCP server for Kestrel orders. A CI job runs Claude Code headless and must use that server's lookup tools, and no other tools, without anyone approving each call. What setup does that?

- **A.** Use the Messages API MCP connector with the path to server.py, so the CI job reaches the server without Claude Code.
- **B.** Describe the tools in CLAUDE.md and ask Claude to start server.py through Bash whenever it needs an order.
- **C.** Pass --mcp-config with the server's command, plus --allowedTools listing only its mcp__kestrel__ tools.
- **D.** Run with --dangerously-skip-permissions, so every tool, the server's included, runs without a prompt.

**Answer: C.** The config tells Claude Code how to start the stdio server; the allowlist lets exactly those tools run unattended and nothing more.

Why A fails: The connector reaches servers over HTTP only; it can't start a local stdio server. Why B fails: No MCP connection at all, and it hands Claude a shell. Why D fails: Removes every permission check, for every tool, in CI.

More practice: the full timed practice exam (53 items, 120 minutes) at https://exams.tertiaryinfotech.com/practice-exams/anthropic/anthropic-ccdv-foundations
