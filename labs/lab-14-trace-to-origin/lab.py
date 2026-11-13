# /// script
# requires-python = ">=3.10"
# dependencies = ["anthropic>=2.0.0"]
# ///
"""Lab 14 · Skill 4.1 Debugging and Error Handling
Read recorded traces, decide whether each failure began in your integration or in the model's output, and eval it.

    uv run lab.py                 # analyse the 7 recorded traces, then replay R-06 live 3 + 3 times
    uv run lab.py --offline       # scripted replies, no network
    uv run lab.py --runs 5        # more live replays per variant (a rate needs more than one run)
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "kit"))
import ccdvf as K  # noqa: E402

HERE = Path(__file__).resolve().parent
TRACES = [json.loads(l) for l in (HERE / "traces.jsonl").read_text().splitlines() if l.strip()]
ORDER_ID, CUSTOMER_ID = re.compile(r"^K-\d{4}$"), re.compile(r"^C-\d{4}$")


def blocks(content):
    """Recorded traces hold dicts; live responses hold SDK objects. Read both the same way."""
    if isinstance(content, str):
        return [{"type": "text", "text": content}]
    return [b if isinstance(b, dict) else {"type": b.type, **{k: getattr(b, k) for k in ("text", "name", "input", "id") if hasattr(b, k)}} for b in content]


def text_of(resp):
    return "".join(b["text"] for b in blocks(resp["content"]) if b["type"] == "text").strip()


def tool_uses(resp):
    return [b for b in blocks(resp.get("content", [])) if b["type"] == "tool_use"]


# ------------------------------------------------------------------ integration checks: did the model get the right data, did we read it right?
def history_ok(run):
    for call in run["calls"]:
        msgs = call["request"]["messages"]
        for i, m in enumerate(msgs):
            ids = {b["id"] for b in blocks(m["content"]) if b["type"] == "tool_use"} if m["role"] == "assistant" else set()
            got = {b.get("tool_use_id") for b in blocks(msgs[i + 1]["content"])} if ids and i + 1 < len(msgs) else set()
            if ids - got:
                return f"tool_use {sorted(ids - got)} has no tool_result in the next message"


def reply_read_ok(run):
    if "reply_sent" in run["app"]:
        want = text_of(run["calls"][-1]["response"])
        if run["app"]["reply_sent"] != want:
            return f"app sent {run['app']['reply_sent']!r} but the text blocks say {want[:40]!r}... (content[0] was a thinking block)"


def input_parsed_ok(run):
    if "parsed_input" in run["app"] and run["calls"]:
        tu = tool_uses(run["calls"][-1]["response"])
        if tu and tu[0]["input"] != run["app"]["parsed_input"]:
            return f"model sent {tu[0]['input']}, app parsed {run['app']['parsed_input']}"


def batch_keyed_ok(run):
    if "batch" in run:
        by_id = {r["custom_id"]: r["label"] for r in run["batch"]["results"]}
        bad = [k for k, v in run["app"]["labels"].items() if by_id[k] != v]
        if bad:
            return f"labels for {bad} don't match their custom_id: results were mapped by position"


# ------------------------------------------------------------------ model-output checks: right data in, wrong answer out
def well_formed(run):
    for call in run["calls"]:
        for tu in tool_uses(call["response"]):
            for k, v in tu["input"].items():
                if (k == "order_id" and not ORDER_ID.match(str(v))) or (k == "customer_id" and not CUSTOMER_ID.match(str(v))):
                    return f"{tu['name']}.{k} = {v!r}: wrong kind of value for that field"


def grounded(run):
    for call in run["calls"]:
        seen = run["ticket"]["body"] + json.dumps(call["request"]["messages"], default=str)
        for tu in tool_uses(call["response"]):
            oid = tu["input"].get("order_id")
            if oid and ORDER_ID.match(oid) and oid not in seen:
                return f"{tu['name']} used {oid}, which is in neither the ticket nor any tool result"


INTEGRATION = [("history", history_ok), ("reply read", reply_read_ok), ("input parsed", input_parsed_ok), ("batch keyed", batch_keyed_ok)]
MODEL = [("well formed", well_formed), ("grounded", grounded)]
FIX = {"history": "return every tool_result, by id, in the next user message", "reply read": "join the text blocks (K.text_of), never content[0]",
       "input parsed": "use the parsed tool_use.input dict, never regex the JSON", "batch keyed": "key batch results by custom_id",
       "well formed": "tighter schema (pattern, strict: true) and a clearer tool description", "grounded": "give a list_orders tool; say 'never guess ids'"}


def origin(run):
    """Integration first: if the model never got the right data, or we misread it, the model is not the suspect."""
    for name, fn in INTEGRATION:
        if why := fn(run):
            return "integration", name, why
    for name, fn in MODEL:
        if why := fn(run):
            return "model", name, why
    return "ok", "-", "every check passed"


# ------------------------------------------------------------------ live replay of R-06, before and after the fix
TOOLS = [{"name": "lookup_order", "description": "Fetch one order by order id (format K-5000).",
          "input_schema": {"type": "object", "properties": {"order_id": {"type": "string"}}, "required": ["order_id"], "additionalProperties": False}}]
LIST = {"name": "list_orders", "description": "List a customer's orders (id, item, date) by customer id (format C-1234). Use it when the ticket gives no order id.",
        "input_schema": {"type": "object", "properties": {"customer_id": {"type": "string"}}, "required": ["customer_id"], "additionalProperties": False}}


def offline_script(n):
    invent = K.msg([K.thinking(), K.tool_use("lookup_order", {"order_id": "K-5010"})], "tool_use")
    asks = K.msg("Could you tell me your order number?")
    listed = K.msg([K.thinking(), K.tool_use("list_orders", {"customer_id": "C-1005"})], "tool_use")
    return [invent if i % 3 != 2 else asks for i in range(n)] + [listed] * n


def main():
    args = K.parse(__doc__.splitlines()[1], lambda p: p.add_argument("--runs", type=int, default=3))
    K.title("Lab 14", "Trace to origin", K.mode(args))

    K.step("isolate the origin of each recorded failure")
    found = []
    for run in TRACES:
        where, check, why = origin(run)
        found.append((run, where, check))
        print(f"  {run['run']}  {where:<12} [{check}]  {run['symptom']}")
        print(K.DIM(f"        evidence: {why}"))
        if check != "-":
            print(K.DIM(f"        fix: {FIX[check]}"))

    K.step("the tiny eval harness: which test would have caught each run?")
    for run, where, check in found:
        caught = [n for n, fn in INTEGRATION + MODEL if fn(run)]
        print(f"  {run['run']}  caught by: {', '.join(caught) or 'nothing (healthy)'}")

    K.step(f"replay R-06: {args.runs} runs as recorded, {args.runs} with the fix, graded by the same eval")
    r6 = next(r for r in TRACES if r["run"] == "R-06")
    ask = r6["calls"][0]["request"]["messages"]
    client = K.client(args, offline_script(args.runs))
    variants = {"as recorded": ("You are the Kestrel support agent. Resolve the ticket with the tools.", TOOLS),
                "with the fix": ("You are the Kestrel support agent. Resolve the ticket with the tools. Use only order ids that appear "
                                 "in the ticket or in tool results. If the customer gives none, call list_orders.", TOOLS + [LIST])}
    graded, spend, rates = 0, 0.0, {}
    for label, (system, tools) in variants.items():
        passed = 0
        for _ in range(args.runs):
            r = K.call(client.messages.create, model=args.model, max_tokens=1000, system=system, tools=tools, messages=ask)
            spend += K.cost(r.usage, args.model)
            run = {"ticket": r6["ticket"], "calls": [{"request": {"messages": ask}, "response": {"content": r.content}}]}
            fails = [n for n, fn in MODEL if fn(run)]
            passed += not fails
            graded += 1
            calls = ", ".join(f"{b['name']}({b['input']})" for b in tool_uses({"content": r.content})) or "no tool call: " + text_of({"content": r.content})[:50]
            print(f"  {label:<13} {'PASS' if not fails else 'FAIL'}  {calls}")
        rates[label] = passed / args.runs
    K.show("grounded rate", "   ".join(f"{k}: {v:.0%}" for k, v in rates.items()))
    K.show("estimated spend (USD)", f"{spend:.5f}")

    K.step("evidence")
    K.check(all(where == run["expected"] for run, where, _ in found), "every recorded failure was traced to the right layer (integration vs model)")
    K.check(sum(w != "ok" for _, w, _ in found) == 6 and found[-1][1] == "ok", "the harness caught all 6 failures and passed the healthy control")
    K.check(graded == 2 * args.runs, f"the same eval graded all {graded} live replays")
    K.finish("Check what the model actually received and what your code read back before blaming the model. Then turn each failure into an eval case.")


if __name__ == "__main__":
    main()
