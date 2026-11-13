# /// script
# requires-python = ">=3.10"
# dependencies = ["anthropic>=2.0.0"]
# ///
"""Lab 26 · Skill 8.1 Tool Implementation
Descriptions decide which tool Claude picks; errors come back as is_error results; a side effect waits for a person.

    uv run lab.py                  # live: vague vs precise descriptions, then a refund with a typo and an approval gate
    uv run lab.py --vague          # live: the refund run with vague descriptions and a bare "error" message
    uv run lab.py --approve yes    # the reviewer approves the refund (default: declines)
    uv run lab.py --web            # also one call with a server tool (web search, about 1 US cent extra)
    uv run lab.py --offline        # scripted replies, no network
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "kit"))
import ccdvf as K  # noqa: E402

CUSTOMERS = {c["id"]: c for c in K.load_json("customers.json")}
ORDERS = {o["id"]: o for o in K.load_json("orders.json")}
MAX_TURNS = 8


def schema(**props):
    return {"type": "object", "properties": {k: {"type": v} for k, v in props.items()}, "required": list(props), "additionalProperties": False}

# Same two functions, two ways of describing them. Names are deliberately generic, as they often are in real code.
VAGUE = {"kestrel_lookup": "Look up records.", "kestrel_search": "Search data."}
PRECISE = {"kestrel_lookup": "Look up ONE customer profile: name, email, tier (gold or standard), country. Input is a customer id (C-1234), "
                             "a name or an email. Use for 'who is', tier and contact questions. Do not use for orders.",
           "kestrel_search": "Search ORDERS: item, SGD amount, status (delivered, in_transit, cancelled), delivery date. Input is an order "
                             "id (K-5000) or a customer id to list all their orders. Use for shipping, status and purchase questions."}
QUERIES = [("Has order K-5004 shipped yet?", "kestrel_search"), ("What tier is the customer with email arjun.nair@example.com?", "kestrel_lookup"),
           ("What has C-1004 bought from us?", "kestrel_search"), ("Is Mei Ling Tan a gold member?", "kestrel_lookup")]


def tools_for(desc, with_actions=False):
    t = [{"name": n, "description": d, "input_schema": schema(query="string")} for n, d in desc.items()]
    if with_actions:
        t.append({"name": "issue_refund", "description": "Refund an order to the original payment method, in SGD. Side effect: moves money. "
                  "A supervisor approves every call before it runs.", "input_schema": schema(order_id="string", amount="number", reason="string")})
    return t


class NotFound(Exception):
    pass


def lookup(q):
    hit = [c for c in CUSTOMERS.values() if q.lower() in (c["id"].lower(), c["email"], c["name"].lower())]
    if not hit:
        raise NotFound(f"No customer matches '{q}'. Use a customer id like C-1001, a full name or an email.")
    return hit[0]


def search(q):
    if q in ORDERS:
        return ORDERS[q]
    hit = [o for o in ORDERS.values() if o["customer"] == q]
    if not hit:
        raise NotFound(f"No order '{q}'. Order ids run K-5001 to K-5008. If the customer gave a wrong id, search by their customer id (C-1234) to list their orders.")
    return hit


HANDLERS = {"kestrel_lookup": lambda i: lookup(i["query"]), "kestrel_search": lambda i: search(i["query"])}   # client tools: your code runs them


def dispatch(block, args, state):
    """The harness: every tool_use gets exactly one tool_result, whatever happens."""
    if block.name == "issue_refund":                    # side effect: a person approves first
        state["approvals"].append(block.input)
        ok = args.approve == "yes"
        K.show("    APPROVAL requested", f"{json.dumps(block.input)} -> {'approved' if ok else 'declined'} by supervisor")
        if not ok:
            return {"type": "tool_result", "tool_use_id": block.id, "is_error": True,
                    "content": "A supervisor declined this refund. Do not retry. Tell the customer a supervisor will contact them within one business day."}
        state["refunds"].append(block.input)
        return {"type": "tool_result", "tool_use_id": block.id, "content": json.dumps({"status": "refunded", **block.input})}
    try:
        return {"type": "tool_result", "tool_use_id": block.id, "content": json.dumps(HANDLERS[block.name](block.input))}
    except NotFound as e:                                # the model can fix this: say how
        state["errors"].append(block.input)
        return {"type": "tool_result", "tool_use_id": block.id, "is_error": True, "content": "error" if args.vague else str(e)}
    except Exception as e:                               # anything else still gets a result, so the loop survives
        return {"type": "tool_result", "tool_use_id": block.id, "is_error": True, "content": f"{block.name} failed: {type(e).__name__}"}


# ------------------------------------------------------------------ offline replies
def fake(kw):
    msgs, tools = kw["messages"], kw.get("tools", [])
    first = msgs[0]["content"]
    if any(t.get("type", "").startswith("web_search") for t in tools):
        return K.msg([K.NS(type="server_tool_use", id="srvtoolu_offline", name="web_search", input={"query": "Singapore courier delays"}),
                      K.NS(type="web_search_tool_result", tool_use_id="srvtoolu_offline", content=[]), K.text("No courier advisories found today.")])
    if "refund" not in first:                                     # part 1: one pick per question
        precise = "ORDERS" in json.dumps(tools)
        right = dict(QUERIES)[first]
        pick = right if precise else "kestrel_lookup"            # with vague text, the first tool looks as good as any
        return K.msg([K.tool_use(pick, {"query": first.split()[2]})], "tool_use")
    turn = sum(m["role"] == "assistant" for m in msgs)
    steps = [K.tool_use("kestrel_search", {"query": "K-5010"}), K.tool_use("kestrel_search", {"query": "C-1001"}),
             K.tool_use("issue_refund", {"order_id": "K-5001", "amount": 189.0, "reason": "strap tore, defective"})]
    if turn < len(steps) and not (turn == 1 and "error" == msgs[-1]["content"][0]["content"]):
        return K.msg([K.thinking(), steps[turn]], "tool_use")
    return K.msg("I've passed your refund for K-5001 to a supervisor, who will contact you within one business day.")


def main():
    args = K.parse(__doc__.splitlines()[1], lambda p: (p.add_argument("--vague", action="store_true"), p.add_argument("--web", action="store_true"),
                                                       p.add_argument("--approve", choices=["yes", "no"], default="no")))
    K.title("Lab 26", "Tool descriptions, errors and approval", K.mode(args))
    client = K.client(args, [fake] * 30)
    spend = 0.0

    K.step("1. same two tools, vague vs precise descriptions: which one does Claude pick?")
    score = {}
    for label, desc in (("vague", VAGUE), ("precise", PRECISE)):
        right = 0
        for q, want in QUERIES:
            r = K.call(client.messages.create, model=args.model, max_tokens=2000, tools=tools_for(desc), tool_choice={"type": "auto", "disable_parallel_tool_use": True},
                       system="You are a Kestrel Outfitters support assistant. Answer by calling one tool.", messages=[{"role": "user", "content": q}])
            spend += K.cost(r.usage, args.model)
            pick = next((b.name for b in K.tool_uses(r)), "no tool")
            right += pick == want
            K.show(f"  {label:<8}{q[:52]:<54}", f"{pick:<15}{'right' if pick == want else 'WRONG, wanted ' + want}")
        score[label] = right

    K.step("2. a refund ticket with a mistyped order id, and a side-effecting tool behind an approval gate")
    state = {"errors": [], "approvals": [], "refunds": []}
    msgs = [{"role": "user", "content": "Ticket from customer C-1001: the strap on my Trailhead 45L backpack tore on the second hike. I think the order was K-5010. Please refund the backpack."}]
    for _ in range(MAX_TURNS):
        r = K.call(client.messages.create, model=args.model, max_tokens=3000, tools=tools_for(VAGUE if args.vague else PRECISE, True), messages=msgs,
                   system="You are the Kestrel Outfitters support agent. Defective items within 30 days of delivery may be refunded; today is 2026-11-13. "
                          "Use the tools. When the records identify the order clearly, act on it without asking the customer to confirm.")
        spend += K.cost(r.usage, args.model)
        msgs.append({"role": "assistant", "content": r.content})
        if r.stop_reason != "tool_use":
            K.show("  reply", K.text_of(r)[:200])
            break
        results = [dispatch(b, args, state) for b in K.tool_uses(r)]
        for b, res in zip(K.tool_uses(r), results):
            K.show(f"    {b.name}({json.dumps(b.input)[:60]})", ("is_error: " if res.get("is_error") else "") + res["content"][:110])
        msgs.append({"role": "user", "content": results})

    if args.web:
        K.step("3. a server tool: Anthropic runs it; your code sends no tool_result")
        r = K.call(client.messages.create, model=args.model, max_tokens=3000, tools=[{"type": "web_search_20250305", "name": "web_search", "max_uses": 1}],
                   messages=[{"role": "user", "content": "In one sentence: is there any current public notice about courier delays in Singapore?"}])
        spend += K.cost(r.usage, args.model)
        K.show("  block types", ", ".join(b.type for b in r.content))
        K.check(r.stop_reason != "tool_use", "the server tool ran inside one API call: no tool_use stop for your code to handle")

    K.step("evidence")
    K.show("  correct picks", f"vague {score['vague']}/{len(QUERIES)}, precise {score['precise']}/{len(QUERIES)}")
    K.show("  estimated spend (USD)", f"{spend:.5f} in tokens" + (" + about 0.01 per web search" if args.web else ""))
    K.check(score["precise"] >= score["vague"] and score["precise"] >= len(QUERIES) - 1, "precise descriptions picked the right tool at least as often")
    K.check(msgs[-1]["role"] == "assistant" and r.stop_reason != "tool_use", "the refund loop ended on stop_reason, not the turn cap")
    if not args.vague:
        K.check(bool(state["errors"]), "the bad order id came back as an is_error tool_result, not a crash")
        K.check(len(state["approvals"]) >= 1, "Claude recovered from the error and reached the refund step")
    K.check(len(state["refunds"]) <= len(state["approvals"]) and (args.approve == "yes" or not state["refunds"]), "no refund ran without a person's approval")
    K.finish("Fix tool selection in the descriptions, return failures as is_error results Claude can act on, and gate side effects with an approval step.")


if __name__ == "__main__":
    main()
