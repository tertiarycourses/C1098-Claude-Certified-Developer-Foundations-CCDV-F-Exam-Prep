# /// script
# requires-python = ">=3.10"
# dependencies = ["anthropic>=2.0.0", "mcp>=2.0"]
# ///
"""Lab 27 · Skill 8.2 MCP Server Development
Start a Kestrel inventory MCP server over stdio, use it as an MCP client, then hand its tools to Claude.

    uv run lab.py                    # real MCP protocol, then Claude calls the server's tools (live)
    uv run lab.py --offline          # real MCP protocol, scripted Claude replies
    uv run lab.py --protocol-only    # MCP protocol only: no Claude call at all
"""
import json
import sys
from pathlib import Path

import anyio
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "kit"))
import ccdvf as K  # noqa: E402

HERE = Path(__file__).resolve().parent
SERVER = HERE / "server.py"
ASK = "A customer in Singapore asks whether the Ultralight tent 2P is in stock. Check, then answer in one sentence."
MAX_TURNS = 6


def as_claude_tool(t):
    """An MCP tool listing becomes a Claude tool definition: same name, description and JSON Schema."""
    return {"name": t.name, "description": t.description or "", "input_schema": t.input_schema}


def text_of(result):
    """A tool result's payload: structured content when the tool declares an output schema, else its text blocks."""
    if result.structured_content:
        return json.dumps(result.structured_content)
    return "\n".join(c.text for c in result.content if getattr(c, "type", "") == "text")


def fake(kw):
    """Scripted Claude: find the SKU, check stock, answer. The tool calls still go to the real server."""
    turn = sum(m["role"] == "assistant" for m in kw["messages"])
    if turn == 0:
        return K.msg([K.thinking(), K.tool_use("list_products", {"category": "shelter"})], "tool_use")
    if turn == 1:
        return K.msg([K.tool_use("get_stock", {"sku": "TENT-2P"})], "tool_use")
    return K.msg("The Ultralight tent 2P is out of stock in our Singapore warehouse; 3 are available from Malaysia.")


async def run(args):
    found, ev = {}, {}
    # The client launches the server as a subprocess. sys.executable is this lab's Python, which has `mcp` installed.
    params = StdioServerParameters(command=sys.executable, args=[str(SERVER)])
    async with stdio_client(params) as (read, write), ClientSession(read, write) as s:
        K.step("1. connect: the client starts server.py and they talk JSON-RPC over stdin/stdout")
        init = await s.initialize()
        caps = init.capabilities
        K.show("  server", init.server_info.name)
        K.show("  capabilities", ", ".join(k for k in ("tools", "resources", "prompts") if getattr(caps, k)))
        ev["caps"] = all(getattr(caps, k) for k in ("tools", "resources", "prompts"))

        K.step("2. list the three primitives: tools (model), resources (application), prompts (user)")
        found["tools"] = (await s.list_tools()).tools
        found["resources"] = (await s.list_resources()).resources
        found["prompts"] = (await s.list_prompts()).prompts
        for t in found["tools"]:
            K.show(f"  tool     {t.name}", (t.description or "").split(".")[0])
        for r in found["resources"]:
            K.show(f"  resource {r.uri}", (r.description or "").split(".")[0])
        for p in found["prompts"]:
            K.show(f"  prompt   {p.name}", f"args: {[a.name for a in p.arguments or []]}")

        K.step("3. use each one, as a host would")
        res = await s.read_resource("inventory://warehouses")
        ev["resource"] = json.loads(res.contents[0].text)
        K.show("  read_resource -> warehouses", ", ".join(ev["resource"]))
        pr = await s.get_prompt("restock_plan", {"sku": "TENT-2P"})
        ev["prompt"] = pr.messages[0].content.text
        K.show("  get_prompt restock_plan", ev["prompt"][:90] + "...")
        ok = await s.call_tool("get_stock", {"sku": "TENT-2P"})
        ev["stock"] = json.loads(text_of(ok))
        K.show("  call_tool get_stock(TENT-2P)", f"is_error={ok.is_error} {ev['stock']['stock']}")
        bad = await s.call_tool("get_stock", {"sku": "TENT-3P"})
        ev["bad"] = (bad.is_error, text_of(bad))
        K.show("  call_tool get_stock(TENT-3P)", f"is_error={bad.is_error} {text_of(bad)}")

        if args.protocol_only:
            return found, ev
        K.step("4. hand the server's tools to Claude; your loop forwards each tool_use to the MCP server")
        client = K.client(args, [fake] * 10)
        tools = [as_claude_tool(t) for t in found["tools"]]
        msgs, ev["claude_calls"] = [{"role": "user", "content": ASK}], []
        for _ in range(MAX_TURNS):
            r = K.call(client.messages.create, model=args.model, max_tokens=2000, tools=tools, messages=msgs,
                       system="You are a Kestrel Outfitters support assistant. Use the inventory tools; never guess stock.")
            msgs.append({"role": "assistant", "content": r.content})
            if r.stop_reason != "tool_use":
                K.show("  Claude", K.text_of(r)[:200])
                break
            results = []
            for b in K.tool_uses(r):
                out = await s.call_tool(b.name, b.input)                    # the real server does the work
                ev["claude_calls"].append(b.name)
                K.show(f"    {b.name}({json.dumps(b.input)})", f"is_error={out.is_error} {' '.join(text_of(out).split())[:80]}")
                results.append({"type": "tool_result", "tool_use_id": b.id, "content": text_of(out), "is_error": bool(out.is_error)})
            msgs.append({"role": "user", "content": results})
        ev["stop"] = r.stop_reason
    return found, ev


def main():
    args = K.parse(__doc__.splitlines()[1], lambda p: p.add_argument("--protocol-only", action="store_true"))
    K.title("Lab 27", "Build an MCP server", "MCP protocol: real, local" + ("" if args.protocol_only else f"; Claude: {K.mode(args)}"))
    found, ev = anyio.run(run, args)

    K.step("5. the same server in Claude Code: .mcp.json in this folder")
    cfg = json.loads((HERE / ".mcp.json").read_text())["mcpServers"]["kestrel-inventory"]
    K.show("  .mcp.json", f"type={cfg['type']} command={cfg['command']} {' '.join(cfg['args'])}")

    K.step("evidence")
    K.check(ev["caps"], "the server advertised tools, resources and prompts at initialize")
    K.check(len(found["tools"]) == 2 and len(found["resources"]) == 1 and len(found["prompts"]) == 1, "listed 2 tools, 1 resource and 1 prompt")
    K.check(ev["stock"]["total"] >= 0 and "SG-Tuas" in ev["resource"] and "TENT-2P" in ev["prompt"], "the tool, the resource and the prompt each returned real data")
    K.check(ev["bad"][0] and "list_products" in ev["bad"][1], "a bad SKU came back as an is_error result that says how to recover")
    K.check(cfg["type"] == "stdio" and "server.py" in cfg["args"], ".mcp.json launches server.py over stdio")
    if not args.protocol_only:
        K.check("get_stock" in ev["claude_calls"] and ev["stop"] != "tool_use", "Claude called the server's get_stock and the loop ended on stop_reason")
    K.finish("Tools are model-controlled, resources application-controlled, prompts user-controlled. A local stdio server is a subprocess: keep stdout for the protocol.")


if __name__ == "__main__":
    main()
