# /// script
# requires-python = ">=3.10"
# dependencies = ["anthropic>=2.0.0"]
# ///
"""Lab 01 · Skill 1.1 Agent Architecture
Route each ticket with one cheap call: fixed workflows for known types, the agent loop only for open-ended ones.

    uv run lab.py              # live: both designs over all 12 tickets, side by side
    uv run lab.py --naive      # live: only the tempting design (every ticket through the agent)
    uv run lab.py --offline    # scripted replies, no network
"""
import json
import re
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "kit"))
import ccdvf as K  # noqa: E402

TODAY = date(2026, 11, 13)   # fixed, so the 30- and 90-day policy windows give the same answer every run
MAX_TURNS = 8                # runaway guard for the agent loop
CUSTOMERS = {c["id"]: c for c in K.load_json("customers.json")}
ORDERS = {o["id"]: o for o in K.load_json("orders.json")}
TICKETS = K.load_jsonl("tickets.jsonl")
POLICY = (K.DATA / "policy.md").read_text()

# The router's only job: pick one label. Known labels have a fixed workflow; open_ended goes to the agent.
ROUTES = {
    "order_status": "Where an order is, delivery times, shipping questions.",
    "refund_request": "The customer asks for money back on a defective item.",
    "exchange_or_replacement": "Wrong size, or a defective item the customer is happy to swap.",
    "cancel_order": "The customer wants to cancel an order.",
    "product_question": "Questions about products or services: colours, care, gift wrap.",
    "open_ended": "The cause is unknown and needs investigation across records: a delivered order "
                  "never arrived, a refund is missing, an account or website problem.",
}
ROUTE_SCHEMA = {"type": "object", "properties": {"route": {"type": "string", "enum": list(ROUTES)}},
                "required": ["route"], "additionalProperties": False}

def tool(name, desc, props):
    return {"name": name, "description": desc, "input_schema": {"type": "object", "properties": {p: {"type": t} for p, t in props.items()},
            "required": list(props), "additionalProperties": False}}

READ_TOOLS = [tool("get_customer", "Look up a customer by id (C-1234): name, tier, country.", {"customer_id": "string"}),
              tool("lookup_order", "Fetch one order by id (K-5000): item, SGD amount, status, delivery date, owner.", {"order_id": "string"}),
              tool("list_customer_orders", "List every order for a customer id. Use when the ticket names no order.", {"customer_id": "string"}),
              tool("escalate_to_human", "Hand the ticket to a person with a summary they can act on.", {"summary": "string"})]
ACTION_TOOLS = [tool("issue_refund", "Refund an order in SGD. Defective items only, within policy.", {"order_id": "string", "amount": "number"}),
                tool("cancel_order", "Cancel an order that is still in transit.", {"order_id": "string"})]


class Meter:
    """Counts what one ticket cost: model calls, input and output tokens, dollars."""
    def __init__(self): self.calls, self.inp, self.out, self.usd = 0, 0, 0, 0.0
    def add(self, resp, model):
        self.calls += 1; self.inp += resp.usage.input_tokens; self.out += resp.usage.output_tokens
        self.usd += K.cost(resp.usage, model)


def order_in(t):
    m = re.search(r"K-\d{4}", t["body"])
    return ORDERS.get(m.group()) if m else None


def classify(client, args, t, meter):
    """One cheap call. Structured output keeps the label inside ROUTES."""
    system = "Classify a Kestrel Outfitters support ticket into exactly one route:\n" + "\n".join(f"- {k}: {v}" for k, v in ROUTES.items())
    r = K.call(client.messages.create, model=args.model, max_tokens=1000, system=system,
               output_config={"effort": "low", "format": {"type": "json_schema", "schema": ROUTE_SCHEMA}},
               messages=[{"role": "user", "content": f"Ticket {t['id']}:\n<ticket>\n{t['subject']}\n{t['body']}\n</ticket>"}])
    meter.add(r, args.model)
    try:
        route = json.loads(K.text_of(r))["route"]
    except (ValueError, KeyError):
        route = "open_ended"                      # unreadable label: send it down the general path
    return route if route in ROUTES else "open_ended"


def workflow(route, t):
    """Fixed steps, decided in code: the same input always gives the same, auditable action."""
    o = order_in(t)
    if o and o["customer"] != t["customer"]:
        return "escalate: the order belongs to another customer (rule 3)"
    days = (TODAY - date.fromisoformat(o["delivered"])).days if o and o["delivered"] else None
    if route == "refund_request":
        if days is None: return "ask for the order id of a delivered order"
        if days > 30: return f"no refund: delivered {days} days ago (rule 1); offer a replacement (rule 6)"
        if o["amount"] > 200: return f"escalate to a supervisor: SGD {o['amount']:.2f} is above the SGD 200 limit (rule 2)"
        return f"refund SGD {o['amount']:.2f} to the original payment method (rule 1)"
    if route == "exchange_or_replacement":
        return "send an exchange label (rule 6)" if days is not None and days <= 90 else "ask for the order id"
    if route == "cancel_order":
        return "cancel the order (rule 4)" if o and o["status"] == "in_transit" else "explain: delivered orders are returned, not cancelled (rule 4)"
    if route == "order_status":
        return f"report status: {o['status']}" if o else "give standard shipping times"
    return "answer from the product FAQ; offer a human if unsure"


def draft(client, args, t, action, meter):
    """The model only writes the words. No tools: it can't change the decision."""
    r = K.call(client.messages.create, model=args.model, max_tokens=800,
               system="Write a 2-3 sentence reply to a Kestrel Outfitters customer. The action is already decided: state it, "
                      "don't change it. Never repeat card, NRIC or phone numbers.",
               messages=[{"role": "user", "content": f"Ticket {t['id']}:\n<ticket>\n{t['body']}\n</ticket>\nDecided action: {action}"}])
    meter.add(r, args.model)


def run_tool(name, inp, actions):
    if name == "get_customer": return CUSTOMERS.get(inp["customer_id"]) or {"error": "not_found"}
    if name == "lookup_order": return ORDERS.get(inp["order_id"]) or {"error": "not_found"}
    if name == "list_customer_orders": return [o for o in ORDERS.values() if o["customer"] == inp["customer_id"]]
    actions.append(f"{name}({json.dumps(inp)})")      # escalate, refund, cancel: simulated, but recorded
    return {"status": "done"}


def agent(client, args, t, tools, meter):
    """The Lab 02 loop: the model picks every next step until stop_reason is not tool_use."""
    msgs = [{"role": "user", "content": f"Ticket {t['id']} from customer {t['customer']}:\n<ticket>\n{t['body']}\n</ticket>"}]
    actions = []
    for _ in range(MAX_TURNS):
        r = K.call(client.messages.create, model=args.model, max_tokens=4000, tools=tools, messages=msgs,
                   system="You are the Kestrel Outfitters support agent. Investigate with the tools, then reply to the customer.\n\n" + POLICY)
        meter.add(r, args.model)
        msgs.append({"role": "assistant", "content": r.content})
        if r.stop_reason != "tool_use":
            break
        msgs.append({"role": "user", "content": [{"type": "tool_result", "tool_use_id": b.id, "content": json.dumps(run_tool(b.name, b.input, actions))}
                                                 for b in K.tool_uses(r)]})
    return r.stop_reason, actions


# ------------------------------------------------------------------ offline: one scripted responder for every call
GOLD = {"T-201": "refund_request", "T-202": "open_ended", "T-203": "order_status", "T-204": "refund_request", "T-205": "exchange_or_replacement",
        "T-206": "refund_request", "T-207": "product_question", "T-208": "exchange_or_replacement", "T-209": "cancel_order",
        "T-210": "open_ended", "T-211": "open_ended", "T-212": "product_question"}

def fake(kw):
    """What a model typically does. Token counts come from the real request size, so the comparison is honest."""
    tid = re.search(r"T-2\d\d", kw["messages"][0]["content"]).group()
    t = next(x for x in TICKETS if x["id"] == tid); o = order_in(t)
    size = len(json.dumps(kw, default=str)) // 4
    if "format" in kw.get("output_config", {}):
        return K.msg([K.thinking(), K.text(json.dumps({"route": GOLD[tid]}))], in_tok=size, out_tok=15)
    if not kw.get("tools"):
        return K.msg(f"Thanks for writing in about {tid}. Here is what happens next.", in_tok=size, out_tok=70)
    turn = sum(m["role"] == "assistant" for m in kw["messages"])
    if turn == 0:
        look = K.tool_use("lookup_order", {"order_id": o["id"]}) if o else K.tool_use("list_customer_orders", {"customer_id": t["customer"]})
        return K.msg([K.thinking(), K.tool_use("get_customer", {"customer_id": t["customer"]}), look], "tool_use", in_tok=size, out_tok=90)
    if turn == 1 and tid in ("T-202", "T-206", "T-210", "T-211"):
        return K.msg([K.tool_use("escalate_to_human", {"summary": f"{tid}: {t['subject']}. Checked customer and orders; needs a person."})], "tool_use", in_tok=size, out_tok=80)
    acts = {"T-201": ("issue_refund", {"order_id": "K-5001", "amount": 189.0}), "T-209": ("cancel_order", {"order_id": "K-5004"})}
    if turn == 1 and tid in acts and len(kw["tools"]) > len(READ_TOOLS):       # the naive agent holds the action tools
        return K.msg([K.tool_use(*acts[tid])], "tool_use", in_tok=size, out_tok=60)
    return K.msg(f"I've looked into {tid} and here is where things stand.", in_tok=size, out_tok=90)


def main():
    args = K.parse(__doc__.splitlines()[1], lambda p: p.add_argument("--naive", action="store_true", help="run only the tempting design"))
    K.title("Lab 01", "Workflow or agent: route first", K.mode(args))
    client = K.client(args, [fake] * 400)
    routed, naive = {}, {}

    if not args.naive:
        K.step("right design: one routing call, a fixed workflow for known types, the agent only for open_ended")
        for t in TICKETS:
            m = Meter(); route = classify(client, args, t, m)
            if route == "open_ended":
                stop, acts = agent(client, args, t, READ_TOOLS, m)     # read-only tools: least privilege
                how = f"agent, ended on {stop}" + (f", {', '.join(a.split('(')[0] for a in acts)}" if acts else "")
            else:
                action = workflow(route, t); draft(client, args, t, action, m); stop = "end_turn"
                how = f"workflow: {action}"
            routed[t["id"]] = (route, m, stop)
            K.show(f"  {t['id']} {route:<24}", how[:95])

    K.step("tempting design: every ticket through the agent loop, with every tool")
    for t in TICKETS:
        m = Meter(); stop, acts = agent(client, args, t, READ_TOOLS + ACTION_TOOLS, m)
        naive[t["id"]] = (m, stop)
        K.show(f"  {t['id']}", f"{m.calls} calls, {m.inp} input tokens, ended on {stop}" + (f", {'; '.join(acts)[:60]}" if acts else ""))

    K.step("evidence")
    if routed:
        print(f"  {'ticket':<7}{'route':<25}{'routed calls/in tok':>21}{'naive calls/in tok':>21}")
        for tid, (route, m, _) in routed.items():
            n = naive[tid][0]
            print(f"  {tid:<7}{route:<25}{m.calls:>8} {m.inp:>11}{n.calls:>9} {n.inp:>11}")
    tot = lambda ms: (sum(m.calls for m in ms), sum(m.inp for m in ms), sum(m.out for m in ms), sum(m.usd for m in ms))
    nt = tot([m for m, _ in naive.values()])
    K.show("naive  total (calls, in, out, USD)", f"{nt[0]}, {nt[1]}, {nt[2]}, {nt[3]:.5f}")
    K.check(all(stop != "tool_use" for _, stop in naive.values()), "every naive agent loop ended on stop_reason, not the turn cap")
    if routed:
        rt = tot([m for _, m, _ in routed.values()])
        K.show("routed total (calls, in, out, USD)", f"{rt[0]}, {rt[1]}, {rt[2]}, {rt[3]:.5f}")
        agents = [tid for tid, (r, _, _) in routed.items() if r == "open_ended"]
        K.show("tickets given to the agent", f"{len(agents)} of {len(TICKETS)}: {', '.join(agents) or 'none'}")
        K.check(all(r in ROUTES for r, _, _ in routed.values()), "every ticket got a route from the fixed label set")
        K.check(all(m.calls == 2 for r, m, _ in routed.values() if r != "open_ended"), "known types took exactly 2 calls: route, then draft (no tools)")
        K.check(len(agents) < len(TICKETS), "the agent ran only for the open-ended tickets, not all 12")
        K.check(rt[1] < nt[1], f"routing used fewer input tokens than the naive design ({rt[1]} vs {nt[1]})")
        K.check(rt[3] < nt[3], f"routing cost less ({rt[3]:.5f} vs {nt[3]:.5f} USD)")
    K.finish("If you can write the steps down before you see the input, it's a workflow. Route first; spend the agent only where the path is unknown.")


if __name__ == "__main__":
    main()
