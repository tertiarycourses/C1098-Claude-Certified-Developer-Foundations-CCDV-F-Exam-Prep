"""Lab 2.4 · Stream the reply with the SDK, and measure what the user waits for.

Run from this folder with the labs environment active:
    python stream.py
"""
import time

import anthropic
from dotenv import load_dotenv

load_dotenv()
client = anthropic.Anthropic()
MODEL = "claude-haiku-5-5"
REQUEST = dict(
    model=MODEL,
    max_tokens=1024,
    output_config={"effort": "low"},
    system="You write for the Kestrel Outfitters support desk.",
    messages=[{"role": "user", "content": "In five short sentences, tell a customer how to care for a waterproof shell jacket."}],
)

# 1. Without streaming: nothing shows until the whole reply is done.
start = time.perf_counter()
plain = client.messages.create(**REQUEST)
plain_total = time.perf_counter() - start
print(f"Non-streamed: the user sees nothing for {plain_total:.2f} s, then the whole reply at once.\n")

# 2. Streaming: text appears as it is generated.
start = time.perf_counter()
first = None
with client.messages.stream(**REQUEST) as stream:
    for text in stream.text_stream:
        if first is None:
            first = time.perf_counter() - start
        print(text, end="", flush=True)
    final = stream.get_final_message()          # the complete message, same shape as messages.create
total = time.perf_counter() - start

print(f"\n\nStreamed: first words after {first:.2f} s, finished after {total:.2f} s.")
print("stop_reason :", final.stop_reason, "| output tokens:", final.usage.output_tokens)
print("Takeaway: streaming doesn't make the reply faster. It makes the wait shorter, because the user reads while Claude writes.")
u = plain.usage.input_tokens + final.usage.input_tokens, plain.usage.output_tokens + final.usage.output_tokens
print(f"Cost of both calls: about US${u[0] * 0.10 / 1e6 + u[1] * 0.50 / 1e6:.6f}")
