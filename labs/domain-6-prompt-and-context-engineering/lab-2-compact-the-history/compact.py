"""Lab 6.2 · Keep the case facts, drop the bulky records.

Builds the same 10-lookup support chat three ways (raw records, pruned records, compacted history),
counts the input tokens of each for free with count_tokens, then asks the final question on the
compacted version. Run from this folder with the labs environment active:
    python compact.py
"""
import json
from pathlib import Path

import anthropic
from dotenv import load_dotenv

load_dotenv()
client = anthropic.Anthropic()
MODEL = "claude-haiku-5-5"       # every lab uses Claude Haiku 5.5
DATA = Path(__file__).resolve().parents[2] / "data"
KEEP = ["id", "customer", "item", "amount", "currency", "status", "delivered"]   # the 7 fields answers need
SYSTEM = "You answer for the Kestrel Outfitters support desk in two sentences."
FINAL = "Thanks for checking all that. Which order did I ask you to refund at the start, and how much was it?"

orders = {o["id"]: o for o in json.loads((DATA / "orders.json").read_text())}


def bulky(order):
    """What a real order-system lookup returns: the 7 useful fields plus 33 that no answer needs."""
    record = dict(order)
    for i in range(33):
        record[f"warehouse_field_{i:02d}"] = f"WH-{order['id']}-{i:02d}-bin-A{i % 7}-lot-{1000 + i}"
    return record


def history(shape):
    """10 turns: the customer asks for a refund on K-5003, then asks the agent to look up 9 more orders."""
    msgs = [{"role": "user", "content": "I'm C-1002. I want a refund on order K-5003, SGD 649. Before that, please check my other orders."},
            {"role": "assistant", "content": "Noted: refund request on K-5003 for SGD 649. I'll look up your orders one by one."}]
    for oid in ["K-5001", "K-5002", "K-5004", "K-5005", "K-5006", "K-5007", "K-5008", "K-5003", "K-5001"]:
        record = bulky(orders[oid]) if shape == "raw" else {k: orders[oid][k] for k in KEEP}
        msgs += [{"role": "user", "content": f"What about {oid}?"},
                 {"role": "assistant", "content": f"Lookup result: {json.dumps(record)}"}]
    return msgs


def compacted():
    """Old turns replaced by a case-facts block that CODE writes, so ids and amounts are copied exactly."""
    facts = ("<case_facts>\ncustomer: C-1002\nrefund_requested: order K-5003, SGD 649.00 (Ultralight tent 2P, delivered 2026-11-05)\n"
             f"orders_checked: {', '.join(sorted(orders))}\n</case_facts>")
    return [{"role": "user", "content": f"Summary of our chat so far:\n{facts}\nPlease keep helping me."},
            {"role": "assistant", "content": "Understood. I have the case facts above."}]


def tokens(msgs):
    return client.messages.count_tokens(model=MODEL, system=SYSTEM, messages=msgs + [{"role": "user", "content": FINAL}]).input_tokens


raw, pruned, compact = history("raw"), history("pruned"), compacted()
t_raw, t_pruned, t_compact = tokens(raw), tokens(pruned), tokens(compact)
print("Input tokens for the next turn (count_tokens is free):")
print(f"  raw 40-field records : {t_raw:6d}")
print(f"  pruned to 7 fields   : {t_pruned:6d}  ({100 * t_pruned / t_raw:.0f}% of raw)")
print(f"  compacted facts      : {t_compact:6d}  ({100 * t_compact / t_raw:.0f}% of raw)")

response = client.messages.create(model=MODEL, max_tokens=1024, system=SYSTEM,
                                  messages=compact + [{"role": "user", "content": FINAL}])
answer = "".join(b.text for b in response.content if b.type == "text")
print("\nAnswer from the compacted history:\n" + answer)
print("\nCheck: the exact order id survived :", "PASS" if "K-5003" in answer else "FAIL")
print("Check: the exact amount survived   :", "PASS" if "649" in answer else "FAIL")
cost = response.usage.input_tokens * 0.10 / 1e6 + response.usage.output_tokens * 0.50 / 1e6
print(f"\nCost        : about US${cost:.6f} for the one call (count_tokens is free)")
print(f"At 1,000 turns, raw history would cost about US${t_raw * 1000 * 0.10 / 1e6:.2f} in input alone; compacted about US${t_compact * 1000 * 0.10 / 1e6:.2f}.")
