# Lab 8.3 · Build a Kestrel MCP server and call it

**Domain 8 · Tools and MCPs · Skill 8.2 MCP Server Development (2.1%)** · In class · about 20 minutes · Model: none (no Claude call in this lab)

You build a Model Context Protocol (MCP) server for Kestrel Outfitters in one Python file: three tools, a resource and a prompt, served over stdio. Then you connect to it with a small MCP client and use each primitive yourself, before any model is involved. In Lab 8.4 you plug the same server into Claude Code and the Claude Agent SDK.

## What you will learn

- The three MCP primitives and who controls each: tools (the model), resources (the application) and prompts (the user).
- How the `mcp` Python package (2.x, class `MCPServer`) turns a decorated function into a tool: the docstring becomes the description and the type hints become the input schema.
- Why a stdio server must log to stderr and never `print()` to stdout.
- The difference between a crash and a tool error the model can act on: `ToolError` returns a result with `is_error: true` and a next step.

## Files in this folder

| File | What it does |
|---|---|
| `server.py` | The MCP server: tools `list_products`, `check_stock`, `lookup_order`; resource `kestrel://policy`; prompt `refund_reply` |
| `inventory.json` | Product SKUs, prices and stock per warehouse, read by the server |
| `client.py` | A plain MCP client: starts `server.py` as a subprocess, lists everything it offers, then calls each primitive |

The server also reads `labs/data/orders.json` and `labs/data/policy.md`, the shared Kestrel data.

## Before you start

Finish the one-time setup in [labs/README.md](../../README.md): `uv` installed and the `.venv` created with the requirements (they include the `mcp` package). This lab makes no API call, so it needs no key. Open a terminal in this folder and activate the environment:

```bash
cd labs/domain-8-tools-and-mcps/lab-3-build-an-mcp-server
source ../../.venv/bin/activate        # Windows PowerShell: ..\..\.venv\Scripts\Activate.ps1
```

## Steps

1. Open `server.py` and find `mcp = MCPServer("kestrel", ...)`. That one object is the server: everything you decorate with `@mcp.tool()`, `@mcp.resource()` or `@mcp.prompt()` is added to it.

2. Read the three tools. Each is an ordinary Python function: `check_stock(sku: str)` becomes a tool whose input schema has one string, `sku`, and whose description is the docstring, which says what it returns and when to use it.

3. Find the `raise ToolError(...)` in `check_stock`. An unknown SKU is a failure the model can fix, so the message says what to do next: call `list_products`, then try again.

4. Find `@mcp.resource("kestrel://policy")` and `@mcp.prompt()`. The policy is context that an application attaches by its URI; `refund_reply` is a template that a person picks, for example as a slash command in Claude Code.

5. Find `logging.basicConfig(stream=sys.stderr, ...)` and `mcp.run(transport="stdio")`. Over stdio, stdout carries the JSON-RPC messages, so all logging goes to stderr.

6. Run the client with `python client.py`. It starts `server.py` as a subprocess, does the MCP handshake, and uses each primitive in turn.

```bash
python client.py
```

What you should see: `Connected to server: kestrel`, the three tools with their descriptions and input schemas, the resource and prompt names, stock for `TENT-2P`, order `K-5003`, then `is_error=True` with the "Call list_products" message for the unknown SKU `TENT-3P`, the first line of the policy, the prompt text, and two `PASS` checks. The `[kestrel-mcp]` lines are the server's own logs on stderr.

7. Open `client.py` and match each numbered line of output to its call: `initialize`, `list_tools`, `call_tool`, `read_resource` and `get_prompt`. Any MCP host, including Claude Code, makes these same calls.

8. Optional, if you have Node.js: open the server in the MCP Inspector with `mcp dev server.py` and call the tools from your browser.

## Run it

```bash
python client.py
```

## Change one thing

Add a fourth tool to `server.py`, for example `@mcp.tool()` on `def shipping_days(country: str) -> int:` with a docstring that says it returns standard shipping days to SG or MY. Run `python client.py` again: the new tool appears in the list with its description and schema, and you changed nothing in the client. That is the point of MCP: one server, discovered by any client.

## Check yourself

- Who decides when each primitive is used? *Tools: the model. Resources: the application, by URI. Prompts: the user, for example from a menu or a slash command.*
- The server works with `client.py`, but under Claude Code it fails with parse errors, and its code has `print("starting...")`. Why? *Over stdio, stdout carries the protocol, so a stray print corrupts it. Log to stderr instead.*
- Why raise `ToolError` with a next step, instead of letting a `KeyError` escape? *`ToolError` returns a result with `is_error: true` and your message, so the model can recover. A crash gives the model only a generic error.*

## Exam angle

An original exam-style question for this lab, written for this course from the exam guide. It is not a real exam item. Pick an answer before you read on.

Kestrel is building a local MCP server for Claude Code on developers' laptops. Claude should check stock when it needs to, the app should attach the support policy as context, and people should pick a 'refund reply' template from a menu. How should the server expose these?

- **A.** Expose all three as tools over stdio, so Claude can call the stock check, the policy or the template whenever it decides.
- **B.** Expose all three as prompts over stdio, so a person picks each one from a menu and stays in control of every call.
- **C.** One resource that holds all three, served over Streamable HTTP so the Messages API MCP connector can read it too.
- **D.** Stock check as a tool, the policy as a resource, and the refund reply as a prompt, served over stdio.

**Answer: D.** Each primitive has a controller: tools are model-controlled, resources application-controlled, prompts user-controlled. A local server fits stdio.

Why A fails: Makes the app's context and the user's template model-driven. Why B fails: Takes the stock check away from the model. Why C fails: The API connector supports tool calls only, and a resource can't run a stock check.

More practice: the full timed practice exam (53 items, 120 minutes) at https://exams.tertiaryinfotech.com/practice-exams/anthropic/anthropic-ccdv-foundations
