#!/usr/bin/env bash
# Lab 1.1 · Your first call to Claude, with curl.
# Sends request.json to the Messages API and prints the HTTP status and the reply.
set -euo pipefail
cd "$(dirname "$0")"
source ../../env.sh                     # loads ANTHROPIC_API_KEY from labs/.env

mkdir -p out
status=$(curl -s https://api.anthropic.com/v1/messages \
  -H "x-api-key: $ANTHROPIC_API_KEY" \
  -H "anthropic-version: 2023-06-01" \
  -H "content-type: application/json" \
  -d @request.json \
  -D out/headers.txt -o out/response.json -w "%{http_code}")

echo "HTTP status: $status"
grep -i "^request-id" out/headers.txt || true
echo "Full body saved to out/response.json. The fields that matter:"
python - <<'PY'
import json
r = json.load(open("out/response.json"))
if "error" in r:
    print("error:", r["error"]["type"], "-", r["error"]["message"]); raise SystemExit
print("content types:", [b["type"] for b in r["content"]])
print("reply        :", " ".join(b["text"] for b in r["content"] if b["type"] == "text"))
print("stop_reason  :", r["stop_reason"])
print("usage        :", r["usage"]["input_tokens"], "in /", r["usage"]["output_tokens"], "out")
print("id           :", r["id"])
PY
