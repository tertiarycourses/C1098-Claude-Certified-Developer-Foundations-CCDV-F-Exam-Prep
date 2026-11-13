"""Lab 1.6 · A subagent reads the history, the lead gets a summary.

The lead agent answers three questions about one customer. Its raw history (orders, tickets and every
courier scan) is long and mostly noise.
  Without a subagent: the raw history sits in the lead's conversation and is re-sent on every turn.
  With a subagent: one separate call reads the raw history in its own context and returns a short summary;
  only the summary enters the lead's conversation.
Compare the lead's input tokens for the two designs.

Run from this folder with the labs environment active:
    python subagent.py                      # customer C-1001
    python subagent.py --customer C-1004
"""
import argparse
import json
import random
from pathlib import Path

import anthropic
from dotenv import load_dotenv

load_dotenv()
client = anthropic.Anthropic()
MODEL = "claude-haiku-5-5"
DATA = Path(__file__).resolve().parents[2] / "data"
QUESTIONS = ["Has this customer had problems with us before? Answer in two sentences.",
             "Which of their orders could still get a refund under the 30-day rule? Today is 13 November 2026.",
             "Write a one-line note for the next agent who handles this customer."]


def raw_history(customer):
    """Everything on file for the customer, including 25 courier scans per order (the noise)."""
    orders = [o for o in json.loads((DATA / "orders.json").read_text()) if o["customer"] == customer]
    tickets = [t for t in map(json.loads, (DATA / "tickets.jsonl").read_text().splitlines()) if t["customer"] == customer]
    rnd, lines = random.Random(7), []
    for o in orders:
        lines.append("ORDER " + json.dumps(o))
        for i in range(25):
            hub = rnd.choice(["SG-CHANGI-03", "SG-TUAS-11", "MY-SHAH-ALAM-2", "SG-JURONG-07"])
            lines.append(f"  scan {o['id']} #{i + 1:02d} 2026-10-{(i % 28) + 1:02d}T{rnd.randint(0, 23):02d}:{rnd.randint(0, 59):02d} "
                         f"hub={hub} event={rnd.choice(['ARRIVED', 'SORTED', 'DEPARTED', 'LOADED'])} weight_kg={rnd.uniform(0.3, 4):.2f}")
    for t in tickets:
        lines.append("TICKET " + json.dumps(t))
    return "\n".join(lines)


def call(system, messages):
    r = client.messages.create(model=MODEL, max_tokens=1024, system=system, messages=messages, output_config={"effort": "low"})
    return "".join(b.text for b in r.content if b.type == "text").strip(), r.usage


def lead(context_block):
    """The lead answers the three questions in one conversation. Returns its total input tokens."""
    system = "You are the lead agent on the Kestrel Outfitters support desk. Answer briefly from the customer record you are given."
    messages, total_in, total_out = [], 0, 0
    for i, q in enumerate(QUESTIONS):
        content = (context_block + "\n\n" + q) if i == 0 else q    # the record goes in once and stays in the history
        messages.append({"role": "user", "content": content})
        answer, usage = call(system, messages)
        messages.append({"role": "assistant", "content": answer})
        total_in += usage.input_tokens
        total_out += usage.output_tokens
        print(f"   Q{i + 1}: {answer[:160]}")
    return total_in, total_out


parser = argparse.ArgumentParser()
parser.add_argument("--customer", default="C-1001")
args = parser.parse_args()
raw = raw_history(args.customer)

print(f"Design A: the lead reads the raw history itself ({len(raw.splitlines())} lines)")
a_in, a_out = lead(f"<customer_record>\n{raw}\n</customer_record>")

print("\nDesign B: a subagent reads the raw history in its own context and returns a summary")
summary, s_usage = call("You are a research subagent. Read the customer's raw history and return only the facts a support agent needs: "
                        "each order (item, amount, status, delivery date) and each past ticket in one line. Ignore courier scans. "
                        "At most 120 words.", [{"role": "user", "content": raw}])
print("   subagent summary:", summary.replace("\n", " ")[:300])
b_in, b_out = lead(f"<customer_summary>\n{summary}\n</customer_summary>")

price = lambda i, o: i * 0.10 / 1e6 + o * 0.50 / 1e6
print(f"\nLead input tokens  A (raw history): {a_in:>6}   B (summary): {b_in:>6}   -> {100 * (1 - b_in / a_in):.0f}% less in the lead's context")
print(f"Subagent read     {s_usage.input_tokens} tokens once, in its own context window")
print(f"Total cost        A: US${price(a_in, a_out):.5f}   B (lead + subagent): US${price(b_in + s_usage.input_tokens, b_out + s_usage.output_tokens):.5f}")
