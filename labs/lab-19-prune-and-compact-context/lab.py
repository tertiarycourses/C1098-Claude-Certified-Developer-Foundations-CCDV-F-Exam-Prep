# /// script
# requires-python = ">=3.10"
# dependencies = ["anthropic>=2.0.0"]
# ///
"""Lab 19 · Skill 6.1 Context Engineering
Prune bulky tool output as it enters history, then compact older turns into a case-facts block.

    uv run lab.py              # live: count tokens per turn, compact, ask the final question both ways
    uv run lab.py --offline    # scripted replies, no network
    uv run lab.py --keep 1     # keep only the last turn raw after compaction
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "kit"))
import ccdvf as K  # noqa: E402

ORDERS = {o["id"]: o for o in K.load_json("orders.json")}
CUSTOMER = "C-1004"   # Daniel Lim: K-5005 sleeping bag (SGD 420) and K-5006 headlamp (SGD 49)
NEEDED = ("id", "customer", "item", "amount", "currency", "status", "delivered")   # all the agent ever uses
REF = re.compile(r"\b(?:ESC|RPL)-\d{4}\b")   # escalation and replacement references: exact identifiers

# A recorded support chat: (customer says, order the agent looked up, agent replied).
CONVO = [
    ("Hi, the zip on my sleeping bag is stuck.", "K-5005", "I can see order K-5005, the Down sleeping bag -5C, SGD 420.00, delivered 11 Oct. What happens when you pull the zip?"),
    ("It jams halfway every time. I'd like a refund.", "K-5005", "K-5005 is inside the 30-day window. SGD 420.00 is above the SGD 200 I can approve, so a supervisor must sign it off."),
    ("Fine. Also my headlamp flickers.", "K-5006", "That's K-5006, the Headlamp 400lm, SGD 49.00, delivered 8 Nov. A replacement is always allowed for a defect."),
    ("A replacement for the headlamp is fine.", "K-5006", "Done: replacement RPL-7781 is booked for K-5006."),
    ("How long will the supervisor take?", "K-5005", "Usually one business day. Your refund request for K-5005 is queued as ESC-3302."),
    ("Can I keep using the bag meanwhile?", "K-5005", "Please don't. Leave the zip as it is so the supervisor can inspect it."),
    ("Did you get the two photos I sent?", "K-5005", "Yes, both photos are attached to ESC-3302."),
    ("Is the headlamp replacement shipping today?", "K-5006", "RPL-7781 ships tomorrow from the Tuas warehouse."),
]
FINAL_Q = "Remind me: which order is waiting for the supervisor, how much is it, and what is the reference?"
TRUTH = {"order_id": "K-5005", "amount_sgd": 420.0, "reference": "ESC-3302"}

SYSTEM = "You are the Kestrel Outfitters support agent. Answer from the case history only."
TOOLS = [{"name": "lookup_order", "description": "Fetch one order by id (format K-5000).",
          "input_schema": {"type": "object", "properties": {"order_id": {"type": "string"}}, "required": ["order_id"], "additionalProperties": False}}]
ANSWER_SCHEMA = {"type": "object", "additionalProperties": False, "required": ["order_id", "amount_sgd", "reference"],
                 "properties": {"order_id": {"type": "string"}, "amount_sgd": {"type": "number"}, "reference": {"type": "string"}}}
SUMMARY_SCHEMA = {"type": "object", "additionalProperties": False, "required": ["customer_goal", "agreed", "open_issues"],
                  "properties": {"customer_goal": {"type": "string"}, "agreed": {"type": "array", "items": {"type": "string"}},
                                 "open_issues": {"type": "array", "items": {"type": "string"}}}}


def full_record(oid, n):
    """What the order service really returns: 40 fields, most of them noise for a support chat."""
    o = ORDERS[oid]
    extra = {"sku": f"KST-{oid[-4:]}-BLK", "warehouse": "SG-TUAS-02", "carrier": "NinjaVan", "tracking_no": f"NV{oid[-4:]}8812SG",
             "weight_g": 1840, "dims_cm": "42x30x18", "hs_code": "9404.30", "tax_code": "SR", "gst_sgd": round(o["amount"] * 0.09 / 1.09, 2),
             "payment_method": "card", "payment_ref": f"PAY-{oid[-4:]}-77", "card_brand": "visa", "fraud_score": 0.03, "risk_flags": [],
             "promo_code": None, "discount_sgd": 0, "loyalty_points": int(o["amount"]), "gift_wrap": False, "gift_message": "",
             "packed_by": "WH-0193", "packed_at": "2026-10-08T09:41:00+08:00", "shipped_at": "2026-10-09T14:05:00+08:00", "eta": "2026-10-11",
             "return_window_days": 30, "supplier": "Northbound Gear Co.", "supplier_po": "PO-55120", "batch": "B2026-37", "qc_passed": True,
             "created_at": "2026-10-07T21:13:00+08:00", "updated_at": f"2026-11-1{n % 3}T08:00:00+08:00", "channel": "web",
             "events": [{"t": f"2026-10-0{d}T1{d}:00:00+08:00", "e": e} for d, e in zip(range(7, 10), ("created", "packed", "shipped"))],
             "internal_notes": "Standard fulfilment. Customer opted out of marketing. Address verified by courier on first attempt. No prior disputes."}
    return {**o, **extra}


def prune(rec):
    """Tool output pruning: only the fields the support task needs enter history."""
    return {k: rec[k] for k in NEEDED}


def history(turns, shape, offset=0):
    """Build the Messages history for the given turns. shape decides what a tool result looks like."""
    msgs = []
    for i, (said, oid, reply) in enumerate(turns, offset + 1):
        tid = f"toolu_lab19_{i:02d}"
        msgs += [{"role": "user", "content": said},
                 {"role": "assistant", "content": [{"type": "tool_use", "id": tid, "name": "lookup_order", "input": {"order_id": oid}}]},
                 {"role": "user", "content": [{"type": "tool_result", "tool_use_id": tid, "content": json.dumps(shape(full_record(oid, i)))}]},
                 {"role": "assistant", "content": reply}]
    return msgs


def case_facts(turns):
    """Built by code, not by the model: exact ids, amounts and references can't be rounded or dropped."""
    orders = {oid: prune(full_record(oid, 0)) for _, oid, _ in turns}
    refs = sorted({r for t in turns for r in REF.findall(t[0] + " " + t[2])})
    return {"customer": CUSTOMER, "orders": list(orders.values()), "references": refs}


def tokens(client, args, msgs):
    r = K.call(client.messages.count_tokens, model=args.model, system=SYSTEM, tools=TOOLS, messages=msgs)
    return r.input_tokens


def ask(client, args, msgs):
    return K.call(client.messages.create, model=args.model, max_tokens=2000, system=SYSTEM, tools=TOOLS, messages=msgs,
                  output_config={"effort": "low", "format": {"type": "json_schema", "schema": ANSWER_SCHEMA}})


def offline_script():
    size = lambda kw: len(json.dumps(kw["messages"], default=str)) // 4   # same rough count the fake count_tokens uses
    summary = {"customer_goal": "Refund for a jammed sleeping bag zip; replacement for a flickering headlamp.",
               "agreed": ["Headlamp replacement booked", "Refund request passed to a supervisor"], "open_issues": ["Supervisor approval of the refund"]}
    return [K.msg(json.dumps(summary)),
            lambda kw: K.msg([K.thinking(), K.text(json.dumps(TRUTH))], in_tok=size(kw), out_tok=40),
            lambda kw: K.msg([K.thinking(), K.text(json.dumps(TRUTH))], in_tok=size(kw), out_tok=40)]


def main():
    args = K.parse(__doc__.splitlines()[1], lambda p: p.add_argument("--keep", type=int, default=2, help="recent turns kept raw after compaction"))
    K.title("Lab 19", "Prune tool output, compact old turns, keep the facts", K.mode(args))
    client = K.client(args, offline_script())
    spend = 0.0

    K.step("one tool result, raw and pruned")
    raw = full_record("K-5005", 1)
    K.show("raw fields", f"{len(raw)}  ({len(json.dumps(raw))} characters)")
    K.show("pruned", json.dumps(prune(raw)))

    K.step("input tokens the next request would send, turn by turn")
    print(f"  {'turn':>4}  {'raw history':>12}  {'pruned history':>15}")
    for t in range(1, len(CONVO) + 1):
        a = tokens(client, args, history(CONVO[:t], lambda r: r))
        b = tokens(client, args, history(CONVO[:t], prune))
        print(f"  {t:>4}  {a:>12,}  {b:>15,}")

    K.step(f"compact: older turns become a case-facts block, the last {args.keep} stay as they were")
    old, recent = CONVO[:-args.keep], CONVO[-args.keep:]
    transcript = "\n".join(f"Customer: {s}\nAgent: {r}" for s, _, r in old)
    resp = K.call(client.messages.create, model=args.model, max_tokens=2000, output_config={"effort": "low", "format": {"type": "json_schema", "schema": SUMMARY_SCHEMA}},
                  messages=[{"role": "user", "content": f"Summarise this support conversation for the agent who continues it.\n<transcript>\n{transcript}\n</transcript>"}])
    spend += K.cost(resp.usage, args.model)
    try:
        story = json.loads(K.text_of(resp)) if resp.stop_reason == "end_turn" else {}
    except json.JSONDecodeError:
        story = {}                              # the facts block below does not depend on the summary
    facts = case_facts(old)
    block = f"<case_facts>\n{json.dumps(facts, indent=1)}\n</case_facts>\n<summary>\n{json.dumps(story, indent=1)}\n</summary>"
    K.show("case facts (from code)", json.dumps(facts)[:240] + " ...")
    K.show("summary (from Claude)", json.dumps(story)[:240])
    compacted = history(recent, prune, offset=len(old))
    compacted[0] = {"role": "user", "content": f"Earlier in this case:\n{block}\n\n{recent[0][0]}"}

    K.step("the final question, asked with each history")
    q = {"role": "user", "content": FINAL_Q}
    naive_msgs, right_msgs = history(CONVO, lambda r: r) + [q], compacted + [q]
    results = {}
    for name, msgs in (("raw history", naive_msgs), ("pruned + compacted", right_msgs)):
        r = ask(client, args, msgs)
        spend += K.cost(r.usage, args.model)
        try:
            ans = json.loads(K.text_of(r))
        except json.JSONDecodeError:
            ans = {}
        results[name] = (r.usage.input_tokens, ans)
        K.show(f"{name:>19}", f"{r.usage.input_tokens:,} input tokens -> {json.dumps(ans)}")

    K.step("evidence")
    raw_in, right_in = results["raw history"][0], results["pruned + compacted"][0]
    ctx = json.dumps(right_msgs)
    every_id = sorted({oid for _, oid, _ in CONVO})
    every_amount = sorted({f"{ORDERS[o]['amount']}" for o in every_id})
    every_ref = sorted({r for t in CONVO for r in REF.findall(t[2])})
    K.show("saving on the final request", f"{1 - right_in / raw_in:.0%} fewer input tokens")
    K.show("estimated spend (USD)", f"{spend:.5f}")
    K.check(right_in < raw_in * 0.5, "the pruned and compacted history sends under half the input tokens")
    K.check(all(o in ctx for o in every_id) and all(a in ctx for a in every_amount), f"every order id and amount survived verbatim {every_id} {every_amount}")
    K.check(all(r in ctx for r in every_ref), f"every reference survived verbatim {every_ref}")
    ans = results["pruned + compacted"][1]
    K.check(ans.get("order_id") == TRUTH["order_id"] and abs(float(ans.get("amount_sgd", 0)) - TRUTH["amount_sgd"]) < 0.01,
            "the compacted context still answers with the right order and amount")
    K.finish("Prune tool output to the fields you need, compact old turns, and copy ids and amounts verbatim in code rather than trusting a summary.")


if __name__ == "__main__":
    main()
