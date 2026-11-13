"""Lab 1.1 · Your first call to Claude, with the Python SDK.

Run from this folder with the labs environment active:
    python first_call.py
"""
import anthropic
from dotenv import load_dotenv

load_dotenv()                    # copies ANTHROPIC_API_KEY from labs/.env into the environment
client = anthropic.Anthropic()   # reads ANTHROPIC_API_KEY by itself: no key in the code
MODEL = "claude-haiku-5-5"       # every lab uses Claude Haiku 5.5

response = client.messages.create(
    model=MODEL,
    max_tokens=1024,             # a hard cap on the reply (thinking counts towards it)
    system="You answer for the Kestrel Outfitters support desk. Reply in one or two sentences.",
    messages=[{"role": "user", "content": "My Trailhead 45L backpack strap tore on the second hike. What are my options?"}],
)

# content is a LIST of blocks. Haiku 5.5 may think first, so pick the text blocks, not content[0].
print("Block types :", [block.type for block in response.content])
print("Reply       :", "".join(block.text for block in response.content if block.type == "text"))
print("stop_reason :", response.stop_reason)       # end_turn = Claude finished on its own
print("Tokens in   :", response.usage.input_tokens)
print("Tokens out  :", response.usage.output_tokens, "(thinking included)")
print("Message id  :", response.id)
print("Request id  :", response._request_id)       # quote this when you report a problem

cost = response.usage.input_tokens * 0.10 / 1e6 + response.usage.output_tokens * 0.50 / 1e6
print(f"Cost        : about US${cost:.6f} at $0.10 / $0.50 per million tokens")
