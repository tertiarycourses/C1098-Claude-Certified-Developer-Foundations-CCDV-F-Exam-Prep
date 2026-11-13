"""Lab 2.5 (part 1) · Send an image: Claude reads a receipt and returns the fields as JSON.

Run from this folder with the labs environment active:
    python vision.py
    python vision.py path/to/another-image.png
"""
import base64
import json
import sys
from pathlib import Path

import anthropic
from dotenv import load_dotenv

load_dotenv()
client = anthropic.Anthropic()
MODEL = "claude-haiku-5-5"

image_path = Path(sys.argv[1] if len(sys.argv) > 1 else "receipt.png")
image_b64 = base64.standard_b64encode(image_path.read_bytes()).decode()

r = client.messages.create(
    model=MODEL,
    max_tokens=1024,
    output_config={"format": {"type": "json_schema", "schema": {
        "type": "object",
        "properties": {"order_id": {"type": "string"}, "item": {"type": "string"},
                       "total_sgd": {"type": "number"}, "date": {"type": "string"}},
        "required": ["order_id", "item", "total_sgd", "date"], "additionalProperties": False}}},
    messages=[{
        "role": "user",
        "content": [   # one user turn can mix blocks: the image first, then the instruction
            {"type": "image", "source": {"type": "base64", "media_type": "image/png", "data": image_b64}},
            {"type": "text", "text": "This is a Kestrel Outfitters receipt. Extract the order id, item, total paid in SGD and the date."},
        ],
    }],
)

fields = json.loads("".join(b.text for b in r.content if b.type == "text"))
print("Extracted   :", json.dumps(fields, indent=2))
print("stop_reason :", r.stop_reason)
print("Tokens in   :", r.usage.input_tokens, "(the image is billed as input tokens)")
print("Check       :", "PASS" if fields["order_id"] == "K-5005" and abs(fields["total_sgd"] - 420) < 0.01 else "FAIL",
      "- order K-5005, SGD 420.00")
print(f"Cost        : about US${r.usage.input_tokens * 0.10 / 1e6 + r.usage.output_tokens * 0.50 / 1e6:.6f}")
