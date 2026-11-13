"""Lab 2.5 (part 2) · Every response says WHY it stopped. Make four calls that stop four different ways.

Run from this folder with the labs environment active:
    python stop_reasons.py
"""
import anthropic
from dotenv import load_dotenv

load_dotenv()
client = anthropic.Anthropic()
MODEL = "claude-haiku-5-5"
used = {"in": 0, "out": 0}


def call(label, **kw):
    r = client.messages.create(model=MODEL, **kw)
    used["in"] += r.usage.input_tokens
    used["out"] += r.usage.output_tokens
    text = "".join(b.text for b in r.content if b.type == "text").strip().replace("\n", " ")
    print(f"\n{label}\n  stop_reason   : {r.stop_reason}")
    if r.stop_sequence:
        print(f"  stop_sequence : {r.stop_sequence!r}")
    print(f"  block types   : {[b.type for b in r.content]}")
    print(f"  text          : {text[:140] or '(no text)'}")
    return r


ask = [{"role": "user", "content": "List three numbered tips for drying a wet tent, one per line, as 1. 2. 3."}]

# 1. end_turn: Claude finished on its own. The only one where the text is complete and final.
call("1. A normal call", max_tokens=1024, messages=ask)

# 2. max_tokens: your cap cut the reply off. HTTP 200, but the answer is INCOMPLETE.
#    (Thinking is switched off here so the small cap lands on the text.)
call("2. A cap that is too small", max_tokens=20, thinking={"type": "disabled"}, messages=ask)

# 3. stop_sequence: generation stopped at a string you chose. The string itself is not in the text.
call("3. A stop sequence", max_tokens=1024, stop_sequences=["3."], messages=ask)

# 4. tool_use: Claude wants your code to run a tool. Your code must answer with a tool_result.
call("4. A tool Claude wants to use", max_tokens=1024,
     tools=[{"name": "get_order", "description": "Look up a Kestrel order by id, e.g. K-5003.",
             "input_schema": {"type": "object", "properties": {"order_id": {"type": "string"}}, "required": ["order_id"]}}],
     messages=[{"role": "user", "content": "What is the status of order K-5003?"}])

print("\nRule: branch on stop_reason BEFORE you use the text. Only end_turn means 'done'.")
print("Others you may meet: pause_turn (a server tool paused a long turn) and refusal (a safety classifier stopped it).")
print(f"Cost of four calls: about US${used['in'] * 0.10 / 1e6 + used['out'] * 0.50 / 1e6:.6f}")
