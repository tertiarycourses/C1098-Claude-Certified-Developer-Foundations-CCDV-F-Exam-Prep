"""Lab 5.5 · Cache the policy prefix and prove it on the bill.

The system prompt holds the instructions, the support policy and the product catalogue: the same on every
call. A cache_control breakpoint after it lets the API store that prefix. Three customer questions follow.
Call 1 writes the cache; calls 2 and 3 read it. The usage fields are the proof.

Run from this folder with the labs environment active:
    python caching.py               # the stable prefix: calls 2 and 3 read the cache
    python caching.py --timestamp   # puts the time at the top of the prompt: watch the cache stop working
"""
import sys
from datetime import datetime
from pathlib import Path

import anthropic
from dotenv import load_dotenv

load_dotenv()                    # copies ANTHROPIC_API_KEY from labs/.env into the environment
client = anthropic.Anthropic()   # reads ANTHROPIC_API_KEY by itself
MODEL = "claude-haiku-5-5"       # every lab uses Claude Haiku 5.5

# Haiku 5.5 prices, US$ per million tokens
IN, OUT = 0.10, 0.50
WRITE, READ = IN * 1.25, IN * 0.10   # a 5-minute cache write costs 1.25x input; a read about 0.1x

instructions = "You answer for the Kestrel Outfitters support desk. Use only the policy and the catalogue below. Reply in two sentences."
prefix = instructions + "\n\n" + Path("../../data/policy.md").read_text() + "\n\n" + Path("catalogue.md").read_text()
questions = ["Is the merino base layer machine washable?",
             "How long does shipping to Malaysia take, and what does it cost?",
             "My Ridgeline 2P tent leaks after three weeks. What can you do?"]

prefix_tokens = client.messages.count_tokens(model=MODEL, system=prefix,
                                             messages=[{"role": "user", "content": "x"}]).input_tokens
print(f"The stable prefix is about {prefix_tokens} tokens (the minimum to cache on Haiku 5.5 is 512).\n")

print(f"{'Call':5}{'Fresh in':>9}{'Cache write':>12}{'Cache read':>11}{'Out':>6}{'US$':>11}  Reply")
usage = []
for i, q in enumerate(questions, 1):
    system_text = prefix
    if "--timestamp" in sys.argv:    # the classic mistake: something that changes on every call, at the top
        system_text = f"Current time: {datetime.now().isoformat()}\n\n" + prefix
    r = client.messages.create(
        model=MODEL,
        max_tokens=1024,
        output_config={"effort": "low"},
        system=[{"type": "text", "text": system_text, "cache_control": {"type": "ephemeral"}}],   # breakpoint after the stable part
        messages=[{"role": "user", "content": q}],                                                # what changes goes after it
    )
    u = r.usage
    cost = u.input_tokens * IN / 1e6 + u.cache_creation_input_tokens * WRITE / 1e6 + u.cache_read_input_tokens * READ / 1e6 + u.output_tokens * OUT / 1e6
    usage.append(u)
    reply = "".join(b.text for b in r.content if b.type == "text").replace("\n", " ")
    print(f"{i:<5}{u.input_tokens:>9}{u.cache_creation_input_tokens:>12}{u.cache_read_input_tokens:>11}{u.output_tokens:>6}{cost:>11.6f}  {reply[:70]}")

reads = sum(u.cache_read_input_tokens for u in usage)
if usage[0].cache_read_input_tokens:
    print("\nCall 1 read the cache too: your previous run wrote it less than 5 minutes ago, and each hit refreshes it.")
print("\nCache working:", "YES - calls 2 and 3 read the prefix" if reads else "NO - cache_read_input_tokens stayed at 0: something in the prefix changes")

# Price 1,000 tickets inside the cache lifetime, from what call 2 measured
P = usage[0].cache_creation_input_tokens or usage[0].cache_read_input_tokens or prefix_tokens   # the cached prefix, as billed
Q = usage[-1].input_tokens       # the fresh tokens per ticket (the question)
O = round(sum(u.output_tokens for u in usage) / len(usage))
no_cache = 1000 * ((P + Q) * IN + O * OUT) / 1e6
cache = (P * WRITE + 999 * P * READ + 1000 * Q * IN + 1000 * O * OUT) / 1e6
print(f"\n1,000 tickets: prefix {P}, fresh {Q} in, {O} out (Haiku 5.5)")
print(f"  No cache        US${no_cache:.3f}")
print(f"  Cache           US${cache:.3f}  ({1 - cache / no_cache:.0%} less)")
print(f"  Batch + cache   US${cache / 2:.3f}  (best case: batches are 50% off and stack with caching)")
