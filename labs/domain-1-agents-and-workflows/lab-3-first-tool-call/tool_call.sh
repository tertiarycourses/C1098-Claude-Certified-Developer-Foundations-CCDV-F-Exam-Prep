#!/usr/bin/env bash
# Lab 1.3 · One tool call, by hand with curl.
# Sends request.json (which defines a get_order tool) and shows what Claude asks for.
set -euo pipefail
cd "$(dirname "$0")"
source ../../env.sh

mkdir -p out
status=$(curl -s https://api.anthropic.com/v1/messages \
  -H "x-api-key: $ANTHROPIC_API_KEY" \
  -H "anthropic-version: 2023-06-01" \
  -H "content-type: application/json" \
  -d @request.json -o out/response.json -w "%{http_code}")

echo "HTTP status: $status"
python - <<'PY'
import json
r = json.load(open("out/response.json"))
if "error" in r:
    print("error:", r["error"]["type"], "-", r["error"]["message"]); raise SystemExit
print("content types:", [b["type"] for b in r["content"]])
print("stop_reason  :", r["stop_reason"], " <- Claude is asking YOUR code to run a tool")
for b in r["content"]:
    if b["type"] == "tool_use":
        print("tool_use     :", json.dumps({"id": b["id"], "name": b["name"], "input": b["input"]}))
print("Claude never runs the tool itself. Your code runs it and sends back a tool_result: see tool_call.py.")
PY
