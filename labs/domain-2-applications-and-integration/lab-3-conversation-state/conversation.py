"""Lab 2.3 · The API remembers nothing: send the history.

Asks a follow-up question twice: once without the earlier turns, once with them.
Run from this folder with the labs environment active:
    python conversation.py
"""
import anthropic
from dotenv import load_dotenv

load_dotenv()
client = anthropic.Anthropic()
MODEL = "claude-haiku-5-5"
SYSTEM = "You answer for the Kestrel Outfitters support desk in one or two sentences."


def ask(messages):
    r = client.messages.create(model=MODEL, max_tokens=1024, system=SYSTEM, messages=messages)
    text = "".join(b.text for b in r.content if b.type == "text")
    return r, text


# Turn 1: the customer introduces themselves.
history = [{"role": "user", "content": "Hi, I'm Mei Ling. My order K-5001, a Trailhead 45L backpack, has a torn strap."}]
r1, reply1 = ask(history)
print("Turn 1 reply   :", reply1)
print("  input tokens :", r1.usage.input_tokens)

follow_up = "What was my order number again, and which item was it?"

# Turn 2, the wrong way: send only the new question.
r2a, reply2a = ask([{"role": "user", "content": follow_up}])
print("\nTurn 2 WITHOUT history:", reply2a)
print("  input tokens :", r2a.usage.input_tokens)

# Turn 2, the right way: append Claude's turn, then the new question, and send the whole list.
history.append({"role": "assistant", "content": r1.content})   # keep Claude's turn exactly as returned
history.append({"role": "user", "content": follow_up})
r2b, reply2b = ask(history)
print("\nTurn 2 WITH history   :", reply2b)
print("  input tokens :", r2b.usage.input_tokens, "(you pay again for every earlier turn you resend)")

print("\nMessages sent on the last call:", [m["role"] for m in history])
print("Check:", "PASS" if "K-5001" in reply2b else "FAIL", "- the reply with history names K-5001")
tokens_in = r1.usage.input_tokens + r2a.usage.input_tokens + r2b.usage.input_tokens
tokens_out = r1.usage.output_tokens + r2a.usage.output_tokens + r2b.usage.output_tokens
print(f"Cost of three calls: about US${tokens_in * 0.10 / 1e6 + tokens_out * 0.50 / 1e6:.6f}")
