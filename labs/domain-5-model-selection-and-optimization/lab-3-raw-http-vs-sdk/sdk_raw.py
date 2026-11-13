"""Lab 5.3 · The same call through the SDK, with the raw HTTP response still in reach.

messages.with_raw_response.create() returns the HTTP response: headers first, then .parse() gives the
usual typed Message. The SDK also adds what the curl script does by hand: the version header, retries
with backoff, a timeout and typed errors.

Run from this folder with the labs environment active:
    python sdk_raw.py
"""
import anthropic
from dotenv import load_dotenv

load_dotenv()                    # copies ANTHROPIC_API_KEY from labs/.env into the environment
client = anthropic.Anthropic()   # reads ANTHROPIC_API_KEY by itself
MODEL = "claude-haiku-5-5"       # every lab uses Claude Haiku 5.5

raw = client.messages.with_raw_response.create(
    model=MODEL,
    max_tokens=1024,
    messages=[{"role": "user", "content": "In one sentence: what is a rate limit?"}],
)
print("HTTP status :", raw.status_code)
print("request-id  :", raw.headers.get("request-id"))
for name, value in sorted(raw.headers.items()):
    if name.lower().startswith("anthropic-ratelimit-"):
        print(f"{name:52} {value}")

message = raw.parse()            # the same typed Message that messages.create() returns
print("\nReply       :", "".join(b.text for b in message.content if b.type == "text"))
print("Python type :", type(message).__name__, "- fields, not dictionary keys: message.usage.output_tokens =", message.usage.output_tokens)

print("\nWhat the SDK does that curl leaves to you")
print(f"- retries      : max_retries = {client.max_retries} (429, 5xx and connection errors, with backoff)")
t = client.timeout
print(f"- timeout      : connect {t.connect:g} s, read {t.read:g} s by default ({t.read / 60:g} minutes)")
print("- errors       : typed exceptions, for example anthropic.RateLimitError, anthropic.NotFoundError")
print("- streaming    : client.messages.stream() parses the server-sent events for you")
cost = message.usage.input_tokens * 0.10 / 1e6 + message.usage.output_tokens * 0.50 / 1e6
print(f"\nCost        : about US${cost:.6f}")
