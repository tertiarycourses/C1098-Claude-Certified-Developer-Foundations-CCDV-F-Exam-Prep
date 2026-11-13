#!/usr/bin/env bash
# Lab 2.3 · The same follow-up with curl: the whole conversation travels in "messages", every time.
set -euo pipefail
cd "$(dirname "$0")"
source ../../env.sh

mkdir -p out
curl -s https://api.anthropic.com/v1/messages \
  -H "x-api-key: $ANTHROPIC_API_KEY" \
  -H "anthropic-version: 2023-06-01" \
  -H "content-type: application/json" \
  -o out/response.json \
  -d '{
    "model": "'"$MODEL"'",
    "max_tokens": 1024,
    "system": "You answer for the Kestrel Outfitters support desk in one or two sentences.",
    "messages": [
      {"role": "user", "content": "Hi, I am Mei Ling. My order K-5001, a Trailhead 45L backpack, has a torn strap."},
      {"role": "assistant", "content": "Sorry to hear that, Mei Ling. A torn strap on K-5001 is covered: we can replace or refund it."},
      {"role": "user", "content": "What was my order number again, and which item was it?"}
    ]
  }'
python - <<'PY'
import json
r = json.load(open("out/response.json"))
if "error" in r:
    print("error:", r["error"]["type"], "-", r["error"]["message"]); raise SystemExit
print("reply       :", " ".join(b["text"] for b in r["content"] if b["type"] == "text"))
print("input tokens:", r["usage"]["input_tokens"], "(all three turns were sent)")
PY
