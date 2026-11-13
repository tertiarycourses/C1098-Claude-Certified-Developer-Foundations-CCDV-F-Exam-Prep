# Lab 27 · A Kestrel inventory MCP server

**Domain 8 · Tools and MCPs · Skill: MCP Server Development (2.1%)** · In class · about 15 minutes

You run a small MCP server (`server.py`) with two tools, one resource and one prompt. `lab.py` starts it as a subprocess over stdio, connects as an MCP client, lists and uses all three primitives, and then hands the server's tools to Claude. The MCP part is real and runs fully offline.

## The exam question

Kestrel's inventory team is building a local MCP server for Claude Code on developers' laptops. It must let Claude check stock when it decides it needs to, let the app attach the warehouse list as context, and give people a "restock plan" template they can pick from a menu. How should the server expose these three things?

- **A.** Expose all three as tools over stdio, so Claude can call the stock check, warehouse list or restock plan whenever it needs one.
- **B.** Expose all three as prompts over stdio, so a person picks each one from a menu and stays in control of every call.
- **C.** Stock checking as a tool, the warehouse list as a resource, and the restock plan as a prompt, served over stdio.
- **D.** One resource holding all three, served over Streamable HTTP so the Messages API MCP connector can read it too.

**Answer: C.** Each primitive has a controller: tools are model-controlled, resources application-controlled, prompts user-controlled. A local server on one machine fits stdio.

Why A fails: Makes the app's context and the user's template model-driven. Why B fails: Takes the stock check away from the model. Why D fails: The API connector supports tool calls only, and a resource can't run a stock check.

## What you will see

| | |
|---|---|
| Tempting design | Everything as a tool, a `print()` for startup messages, and a stack trace when a SKU is wrong. |
| Right design | A tool, a resource and a prompt, each for its controller; logs on stderr; a `ToolError` whose text tells Claude how to recover. |
| Evidence | The capabilities, the three listings, a real `read_resource`, `get_prompt` and two `call_tool` results (one `is_error`), then Claude calling the server's `get_stock` through your loop. |

## Run it

From this folder:

```bash
uv run lab.py --offline          # real MCP protocol, scripted Claude
uv run lab.py                    # real MCP protocol, live Claude
uv run lab.py --protocol-only    # MCP only, no Claude at all
```

The live Claude step costs well under 0.1 US cents on `claude-haiku-5-5`. The MCP part costs nothing: it is two local processes.

To use the server from Claude Code, start `claude` in this folder: it finds `.mcp.json` and asks you to approve the `kestrel-inventory` server. Then ask "Is the Ultralight tent 2P in stock?". The same file works with `claude -p ... --mcp-config .mcp.json`.

## Steps

1. Open `server.py`. `MCPServer` is the high-level server class in `mcp` 2.x (it was called FastMCP in 1.x). Each decorator declares one primitive. The docstrings become the descriptions Claude reads.
2. Run `uv run lab.py --offline`. Lines starting `[kestrel-inventory]` are the server's own logs. They go to **stderr**, because on stdio, stdout carries the protocol.
3. In step 3, `get_stock("TENT-3P")` raises a `ToolError`. The client receives a normal result with `is_error=True` and the recovery text. That is a tool execution error. An unknown tool name would be a JSON-RPC protocol error instead.
4. Find `as_claude_tool()` in `lab.py`. An MCP tool listing turns into a Claude tool definition with no changes: name, description, JSON Schema. Your loop forwards each `tool_use` to `session.call_tool()`.
5. Run it live and read the order of Claude's calls. It usually lists products to find the SKU, then checks stock, because the description of `get_stock` tells it to.

## Check yourself

- A server works when run by itself, but fails under a host with parse errors. Its code has `print("starting...")`. What's wrong? *On stdio, stdout carries the JSON-RPC messages. Log to stderr.*
- Can the Messages API's MCP connector use this stdio server? *Not directly. The connector needs a server reachable over HTTP, and it supports tool calls only. Claude Code, or your own client as in this lab, can use stdio.*

## Change one thing

Add `print("starting kestrel-inventory...")` just below `mcp = MCPServer(...)` in `server.py` and run `uv run lab.py --protocol-only`. This Python client logs `Failed to parse JSONRPC message from server` and skips the line; stricter hosts drop the connection. Remove the line afterwards.

## Files

- `server.py`: the MCP server (two tools, one resource, one prompt) over stdio.
- `inventory.json`: stock per SKU and warehouse (fictional).
- `.mcp.json`: the project-scope config Claude Code reads to launch the server.
- `lab.py`: the MCP client, the three primitives in use, and the Claude bridge.
- `../kit/ccdvf.py`: shared helpers.
