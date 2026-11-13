"""Lab 5.1 · Count tokens before you pay for them, with the Python SDK.

Counts a request three ways before sending it, estimates the cost, then sends it and compares the
prediction with the usage the API bills. Counting is free; sending is not.

Run from this folder with the labs environment active:
    python count_tokens.py
"""
from pathlib import Path

import anthropic
from dotenv import load_dotenv

load_dotenv()                    # copies ANTHROPIC_API_KEY from labs/.env into the environment
client = anthropic.Anthropic()   # reads ANTHROPIC_API_KEY by itself
MODEL = "claude-haiku-5-5"       # every lab uses Claude Haiku 5.5
PRICE_IN, PRICE_OUT = 0.10, 0.50 # US$ per million tokens on Haiku 5.5 (prompts up to 100K tokens)

policy = Path("../../data/policy.md").read_text()
tickets = Path("../../data/tickets.jsonl").read_text()
question = "Which of these tickets ask for money back? List the ticket ids only."

requests = {
    "Question only": dict(messages=[{"role": "user", "content": question}]),
    "+ the support policy as the system prompt": dict(system=policy, messages=[{"role": "user", "content": question}]),
    "+ all 12 tickets in the message": dict(system=policy, messages=[{"role": "user", "content": f"{tickets}\n\n{question}"}]),
}

print(f"{'Request':44}{'Words':>7}{'Tokens':>8}  Tokens per word")
for name, body in requests.items():
    words = len((body.get("system", "") + " " + body["messages"][0]["content"]).split())
    n = client.messages.count_tokens(model=MODEL, **body).input_tokens
    print(f"{name:44}{words:>7}{n:>8}  {n / words:.2f}")

body = requests["+ all 12 tickets in the message"]
predicted = client.messages.count_tokens(model=MODEL, **body).input_tokens
print(f"\nBefore sending: {predicted} input tokens, about US${predicted * PRICE_IN / 1e6:.6f} of input")

r = client.messages.create(model=MODEL, max_tokens=1024, **body)
print("Reply           :", "".join(b.text for b in r.content if b.type == "text").replace("\n", " "))
print("Billed input    :", r.usage.input_tokens, "tokens (predicted", predicted, ")")
print("Billed output   :", r.usage.output_tokens, "tokens, thinking included:", r.usage.output_tokens_details.thinking_tokens)
cost = r.usage.input_tokens * PRICE_IN / 1e6 + r.usage.output_tokens * PRICE_OUT / 1e6
print(f"Cost            : about US${cost:.6f}. Output tokens cost 5x input tokens on Haiku 5.5.")
