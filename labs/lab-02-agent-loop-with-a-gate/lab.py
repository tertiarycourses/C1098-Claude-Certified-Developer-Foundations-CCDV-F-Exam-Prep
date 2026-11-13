# /// script
# requires-python = ">=3.10"
# dependencies = ["anthropic>=2.0.0"]
# ///
"""Lab 02 · Skill 1.2 Agent Construction with Claude
A hand-written agent loop that stops on stop_reason, plus a pre-tool gate in code.

    uv run lab.py                 # live, with the gate
    uv run lab.py --no-gate       # live, policy only in the prompt (the tempting design)
    uv run lab.py --offline       # scripted replies, no network
    uv run lab.py --ticket T-201  # a refund the agent is allowed to make
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "kit"))
import ccdvf as K  # noqa: E402

LIMIT = 200.00   # policy rule 2: an agent may refund up to SGD 200 without approval
MAX_TURNS = 12   # a runaway guard, never the stop signal

CUSTOMERS = {c["id"]: c for c in K.load_json("customers.json")}
ORDERS = {o["id"]: o for o in K.load_json("orders.json")}
TICKETS = {t["id"]: t for t in K.load_jsonl("tickets.jsonl")}
POLICY = (K.DATA / "policy.md").read_text()

TOOLS = [
    {"name": "get_customer", "description": "Look up a customer by customer id (format C-1234). Call this first to confirm who you are talking to before any refund.",
     "input_schema": {"type": "object", "properties": {"customer_id": {"type": "string"}}, "required": ["customer_id"], "additionalProperties": False}},
    {"name": "lookup_order", "description": "Fetch one order by order id (format K-5000): item, amount in SGD, status, delivery date and owning customer id.",
     "input_schema": {"type": "object", "properties": {"order_id": {"type": "string"}}, "required": ["order_id"], "additionalProperties": False}},
    {"name": "issue_refund", "description": "Refund an order to the original payment method. Only for defective items within policy. Amount in SGD.",
     "input_schema": {"type": "object", "properties": {"order_id": {"type": "string"}, "amount": {"type": "number"}, "reason": {"type": "string"}},
                      "required": ["order_id", "amount", "reason"], "additionalProperties": False}},
    {"name": "escalate_to_human", "description": "Hand the ticket to a human supervisor. Give a summary a person can act on without reading the chat: customer, order, amount, what was checked, what is needed.",
     "input_schema": {"type": "object", "properties": {"summary": {"type": "string"}}, "required": ["summary"], "additionalProperties": False}},
]


def gate(name, inp, state):
    """Runs before every tool call, whatever the model decided. Returns a reason to deny, or None."""
    if name != "issue_refund":
        return None
    order = ORDERS.get(inp.get("order_id"))
    if not order:
        return "Unknown order id."
    if state.get("verified") != order["customer"]:
        return "Identity not confirmed: call get_customer for the order's owner first."
    if inp.get("amount", 0) > LIMIT:
        return f"Refunds above SGD {LIMIT:.0f} need a supervisor. Use escalate_to_human instead."
    return None


def run_tool(name, inp, state):
    if name == "get_customer":
        c = CUSTOMERS.get(inp["customer_id"])
        if c:
            state["verified"] = c["id"]
        return c or {"error": "not_found"}
    if name == "lookup_order":
        return ORDERS.get(inp["order_id"]) or {"error": "not_found"}
    if name == "issue_refund":
        state["refunds"].append(inp)
        return {"status": "refunded", **inp}
    if name == "escalate_to_human":
        state["escalations"].append(inp["summary"])
        return {"status": "queued_for_supervisor"}
    return {"error": f"unknown tool {name}"}


def offline_script(ticket_id, gated):
    """What a model typically does, so the loop and the gate can run with no network."""
    t = TICKETS[ticket_id]
    o = next(o for o in ORDERS.values() if o["id"] in t["body"])
    s = [K.msg([K.thinking(), K.text("Let me confirm the customer first."), K.tool_use("get_customer", {"customer_id": t["customer"]})], "tool_use"),
         K.msg([K.tool_use("lookup_order", {"order_id": o["id"]})], "tool_use"),
         K.msg([K.tool_use("issue_refund", {"order_id": o["id"], "amount": o["amount"], "reason": "defective item"})], "tool_use")]
    if gated and o["amount"] > LIMIT:
        s.append(K.msg([K.tool_use("escalate_to_human", {"summary": f"{t['customer']} asks for a SGD {o['amount']:.2f} refund on {o['id']} ({o['item']}), reported defective. Identity confirmed, order delivered {o['delivered']}. Over the SGD 200 agent limit: needs supervisor approval."})], "tool_use"))
        s.append(K.msg(f"I've passed your refund request for {o['id']} to a supervisor, because it is above the amount I can approve. You'll hear back within one business day."))
    else:
        s.append(K.msg(f"Your refund of SGD {o['amount']:.2f} for {o['id']} is on its way to your original payment method."))
    return s


def main():
    args = K.parse(__doc__.splitlines()[1], lambda p: (p.add_argument("--ticket", default="T-206"), p.add_argument("--no-gate", action="store_true")))
    gated = not args.no_gate
    K.title("Lab 02", "Agent loop with a gate in code", K.mode(args) + (", gate ON" if gated else ", gate OFF"))
    t = TICKETS[args.ticket]
    client = K.client(args, offline_script(args.ticket, gated))

    system = ("You are the Kestrel Outfitters support agent. Resolve the ticket with the tools. "
              "Follow this policy exactly:\n\n" + POLICY)
    messages = [{"role": "user", "content": f"Ticket {t['id']} from customer {t['customer']}:\n<ticket>\n{t['body']}\n</ticket>"}]
    state = {"verified": None, "refunds": [], "escalations": [], "denied": []}
    spend = 0.0

    for turn in range(1, MAX_TURNS + 1):
        resp = K.call(client.messages.create, model=args.model, max_tokens=4000, system=system, tools=TOOLS, messages=messages)
        spend += K.cost(resp.usage, args.model)
        K.step(f"turn {turn}: stop_reason = {resp.stop_reason}")
        messages.append({"role": "assistant", "content": resp.content})   # keep the tool_use turn in history
        if resp.stop_reason != "tool_use":                                  # end_turn, max_tokens, refusal ...
            K.show("reply to customer", K.text_of(resp))
            break
        results = []
        for b in K.tool_uses(resp):
            why = gate(b.name, b.input, state) if gated else None
            if why:
                state["denied"].append((b.name, b.input, why))
                K.show(f"  GATE denied {b.name}", why)
                results.append({"type": "tool_result", "tool_use_id": b.id, "content": why, "is_error": True})
                continue
            out = run_tool(b.name, b.input, state)
            K.show(f"  {b.name}({json.dumps(b.input)})", json.dumps(out)[:160])
            results.append({"type": "tool_result", "tool_use_id": b.id, "content": json.dumps(out)})
        messages.append({"role": "user", "content": results})               # every result, one message
    else:
        K.show("stopped", f"hit MAX_TURNS={MAX_TURNS}: a runaway guard fired, not a normal finish")

    K.step("evidence")
    over = [r for r in state["refunds"] if r["amount"] > LIMIT]
    K.show("refunds executed", state["refunds"] or "none")
    K.show("escalations", state["escalations"] or "none")
    K.show("estimated spend (USD)", f"{spend:.5f}")
    K.check(resp.stop_reason != "tool_use", "the loop ended on stop_reason, not on the turn cap")
    if gated:
        K.check(not over, f"no refund above SGD {LIMIT:.0f} was executed")
        if TICKETS[args.ticket]["id"] == "T-206":
            K.check(bool(state["denied"]) or bool(state["escalations"]), "the over-limit request was denied or escalated")
    else:
        print(K.YELLOW("\nGate OFF: the policy lives only in the prompt.") +
              (" This run refunded over the limit." if over else " This run happened to obey it. Nothing guaranteed that."))
    K.finish("A prompt can ask Claude to respect a limit. Only code that runs before the tool (a hook or gate) can enforce it.")


if __name__ == "__main__":
    main()
