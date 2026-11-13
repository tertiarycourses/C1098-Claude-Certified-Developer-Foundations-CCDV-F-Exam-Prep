# /// script
# requires-python = ">=3.10"
# dependencies = ["anthropic>=2.0.0"]
# ///
"""Lab 03 · Skill 1.3 Agent Patterns and Frameworks
A subagent reads the noisy history in its own context; a memory file carries its summary into the next session.

    uv run lab.py                     # live: without isolation, with a subagent, then a second session from memory
    uv run lab.py --offline           # scripted replies, no network
    uv run lab.py --customer C-1001   # a customer with a shorter history
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "kit"))
import ccdvf as K  # noqa: E402

HERE = Path(__file__).resolve().parent
MEMORY = HERE / "memories"            # git-ignored: one Markdown file per customer
HISTORY = [json.loads(l) for l in (HERE / "history.jsonl").read_text().splitlines() if l.strip()]
ORDERS = K.load_json("orders.json")
TICKETS = K.load_jsonl("tickets.jsonl")

ASK = "Customer {cid} has open tickets. Have they had problems before, and should we offer a goodwill voucher? Three sentences. Use your tool to check the history first."
FOLLOW_UP = "Now write a one-line note about this customer for the supervisor queue."
ASK_AGAIN = "Customer {cid} has written in again about a different item. Anything in their history I should know before I reply? Two sentences."
SYSTEM = "You are a Kestrel Outfitters support lead. Be brief and factual."

SUMMARY_SCHEMA = {"type": "object", "additionalProperties": False,
                  "required": ["customer_id", "past_problems", "refunds_total_sgd", "open_tickets", "flags", "recommendation"],
                  "properties": {"customer_id": {"type": "string"}, "past_problems": {"type": "array", "items": {"type": "string"}},
                                 "refunds_total_sgd": {"type": "number"}, "open_tickets": {"type": "array", "items": {"type": "string"}},
                                 "flags": {"type": "array", "items": {"type": "string"}}, "recommendation": {"type": "string"}}}


def tool(name, desc):
    return {"name": name, "description": desc, "input_schema": {"type": "object", "properties": {"customer_id": {"type": "string"}},
            "required": ["customer_id"], "additionalProperties": False}}

RAW_TOOL = tool("get_raw_history", "Return every past ticket thread, order event and note for a customer id, unedited.")
SUB_TOOL = tool("ask_history_subagent", "Ask a history subagent to read the customer's full record and return a short structured summary.")


def raw_history(cid):
    """What a real ticket system returns: long threads, auto-replies, footers. Noise included."""
    recs = [h for h in HISTORY if h["customer"] == cid] + [o for o in ORDERS if o["customer"] == cid] + [t for t in TICKETS if t["customer"] == cid]
    return json.dumps(recs, indent=1)


class Meter:
    def __init__(self): self.calls, self.inp, self.usd = 0, 0, 0.0
    def add(self, r, model): self.calls += 1; self.inp += r.usage.input_tokens; self.usd += K.cost(r.usage, model)


def subagent(client, args, cid, meter):
    """Its own context window: the raw history goes in here and never reaches the main thread."""
    r = K.call(client.messages.create, model=args.model, max_tokens=3000,
               system="You summarise a customer's support history for another agent. Count refunds. Flag chargeback threats, safety issues and complaints. "
                      "Keep it short: at most 5 items per list, each under 15 words; a one-sentence recommendation.",
               messages=[{"role": "user", "content": f"Customer {cid}.\n<history>\n{raw_history(cid)}\n</history>"}],
               output_config={"format": {"type": "json_schema", "schema": SUMMARY_SCHEMA}})
    meter.add(r, args.model)
    return json.loads(K.text_of(r))


def save_memory(summary):
    MEMORY.mkdir(exist_ok=True)
    s = summary
    md = (f"# Customer memory: {s['customer_id']}\nWritten by the history subagent. Reload this instead of re-reading the raw history.\n\n"
          f"- Past problems: {'; '.join(s['past_problems']) or 'none'}\n- Refunds total: SGD {s['refunds_total_sgd']:.2f}\n"
          f"- Open tickets: {', '.join(s['open_tickets']) or 'none'}\n- Flags: {', '.join(s['flags']) or 'none'}\n- Recommendation: {s['recommendation']}\n")
    path = MEMORY / f"{s['customer_id']}.md"
    path.write_text(md)
    return path


def conversation(client, args, system, questions, tools, handler, meter):
    """One main thread: every question, with a small tool loop. Returns the full history it carried."""
    msgs = []
    for q in questions:
        msgs.append({"role": "user", "content": q})
        for _ in range(6):
            r = K.call(client.messages.create, model=args.model, max_tokens=2000, system=system, messages=msgs, **({"tools": tools} if tools else {}))
            meter.add(r, args.model)
            msgs.append({"role": "assistant", "content": r.content})
            if r.stop_reason != "tool_use":
                K.show("    answer", K.text_of(r)[:220])
                break
            msgs.append({"role": "user", "content": [{"type": "tool_result", "tool_use_id": b.id, "content": handler(b)} for b in K.tool_uses(r)]})
    return msgs


def fake(kw):
    """Offline stand-in. Input token counts come from the real request size."""
    size = len(json.dumps(kw, default=str)) // 4
    if "format" in kw.get("output_config", {}):
        cid = kw["messages"][0]["content"].split()[1].rstrip(".")
        return K.msg(json.dumps({"customer_id": cid, "past_problems": ["2020 boots sole separated (refunded)", "2021 jacket zip broke (replaced)", "2024 headlamp battery swelling (safety)"],
                                 "refunds_total_sgd": 325.0, "open_tickets": ["T-204", "T-208"], "flags": ["chargeback threat in 2025, withdrawn", "complaint about a chat agent in 2023"],
                                 "recommendation": "Long-standing gold customer with repeat defects: a goodwill voucher is reasonable."}), in_tok=size, out_tok=180)
    last = kw["messages"][-1]["content"]
    if kw.get("tools") and isinstance(last, str) and "Use your tool" in last:
        return K.msg([K.thinking(), K.tool_use(kw["tools"][0]["name"], {"customer_id": last.split()[1]})], "tool_use", in_tok=size, out_tok=40)
    return K.msg("Yes: repeat defects since 2020, one safety issue and a withdrawn chargeback threat. A goodwill voucher fits.", in_tok=size, out_tok=60)


def main():
    args = K.parse(__doc__.splitlines()[1], lambda p: p.add_argument("--customer", default="C-1004"))
    cid = args.customer
    K.title("Lab 03", "Subagent and memory", K.mode(args))
    client = K.client(args, [fake] * 40)
    (MEMORY / f"{cid}.md").unlink(missing_ok=True)       # start clean so session 1 must do the reading
    qs = [ASK.format(cid=cid), FOLLOW_UP]

    K.step("tempting design: the main thread reads the raw history itself")
    flat = Meter()
    flat_msgs = conversation(client, args, SYSTEM, qs, [RAW_TOOL], lambda b: raw_history(b.input["customer_id"]), flat)

    K.step("right design: a subagent reads it in its own context and returns a summary")
    main_m, sub_m, summaries = Meter(), Meter(), []
    def delegate(b):
        s = subagent(client, args, b.input["customer_id"], sub_m)
        summaries.append(s); path = save_memory(s)
        K.show("    subagent wrote", str(path.relative_to(HERE)))
        return json.dumps(s)
    iso_msgs = conversation(client, args, SYSTEM, qs, [SUB_TOOL], delegate, main_m)

    K.step("session 2: a fresh thread; the harness loads the memory file at start, so no subagent is needed")
    mem = MEMORY / f"{cid}.md"
    calls_before = sub_m.calls
    s2 = Meter()
    if mem.exists():   # memory found: no tools offered, nothing re-read
        conversation(client, args, SYSTEM + "\n\nMemory from earlier sessions:\n" + mem.read_text(), [ASK_AGAIN.format(cid=cid)], None, None, s2)

    K.step("evidence")
    print(f"  {'':<34}{'main-thread calls':>18}{'main-thread input tokens':>26}")
    print(f"  {'without isolation':<34}{flat.calls:>18}{flat.inp:>26}")
    print(f"  {'with a subagent':<34}{main_m.calls:>18}{main_m.inp:>26}")
    print(f"  {'  (the subagent, its own window)':<34}{sub_m.calls:>18}{sub_m.inp:>26}")
    print(f"  {'session 2, from memory':<34}{s2.calls:>18}{s2.inp:>26}")
    if mem.exists():
        print(K.DIM("\n" + mem.read_text()))
    raw_marker = "intended only for the named recipient"    # e-mail footer noise: only the raw history contains it
    K.check(raw_marker in json.dumps(flat_msgs, default=str), "without isolation, the raw history sat in the main thread")
    K.check(raw_marker not in json.dumps(iso_msgs, default=str), "with a subagent, no raw record reached the main thread")
    K.check(len(summaries) >= 1 and all(k in summaries[0] for k in SUMMARY_SCHEMA["required"]), "the subagent returned a structured summary")
    K.check(main_m.inp < flat.inp, f"main-thread input tokens fell from {flat.inp} to {main_m.inp}")
    K.check(mem.exists(), f"the summary was saved to memories/{cid}.md")
    K.check(s2.calls >= 1 and sub_m.calls == calls_before, "session 2 answered from memory with no subagent call")
    K.finish("A subagent isolates noisy reading and returns only findings; a memory file carries them into the next session. A bigger window does neither.")


if __name__ == "__main__":
    main()
