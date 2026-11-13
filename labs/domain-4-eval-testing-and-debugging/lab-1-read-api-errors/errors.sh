#!/usr/bin/env bash
# Lab 4.1 · Break the request on purpose: read 400, 401, 404 and 200.
# Sends five requests with curl. Four are broken in a different way; the last one is correct.
# For each, prints the HTTP status, error.type, the error message and the request-id.
set -euo pipefail
cd "$(dirname "$0")"
source ../../env.sh                     # loads ANTHROPIC_API_KEY from labs/.env

mkdir -p out
GOOD='{"model": "claude-haiku-5-5", "max_tokens": 1024, "messages": [{"role": "user", "content": "Say OK."}]}'

send() {   # send <label> <api key> <json body>
  local label="$1" key="$2" body="$3"
  local status
  status=$(curl -s https://api.anthropic.com/v1/messages \
    -H "x-api-key: $key" \
    -H "anthropic-version: 2023-06-01" \
    -H "content-type: application/json" \
    -d "$body" \
    -D out/headers.txt -o out/body.json -w "%{http_code}")
  echo "=== $label"
  echo "HTTP status : $status"
  grep -i "^request-id" out/headers.txt | sed 's/^/            /' || true
  python - <<'PY'
import json
r = json.load(open("out/body.json"))
if r.get("type") == "error":
    print("error.type  :", r["error"]["type"])
    print("message     :", r["error"]["message"][:160])
else:
    print("reply       :", " ".join(b["text"] for b in r["content"] if b["type"] == "text"))
    print("stop_reason :", r["stop_reason"])
PY
  echo
}

# 1. A required field is missing: max_tokens. Your request is wrong. Retrying changes nothing.
send "1. Missing max_tokens" "$ANTHROPIC_API_KEY" \
  '{"model": "claude-haiku-5-5", "messages": [{"role": "user", "content": "Say OK."}]}'

# 2. The body is not valid JSON (a trailing comma). Also your request.
send "2. Broken JSON" "$ANTHROPIC_API_KEY" \
  '{"model": "claude-haiku-5-5", "max_tokens": 1024, "messages": [],}'

# 3. A wrong key. Obviously fake, so nothing real is ever sent. Fix the credential, don't retry.
send "3. Wrong API key" "sk-ant-api03-THIS-IS-A-FAKE-KEY-FOR-LAB-4-1" "$GOOD"

# 4. A model id with a typo. Fix the config, don't retry.
send "4. Unknown model" "$ANTHROPIC_API_KEY" \
  '{"model": "claude-haiku-5-55", "max_tokens": 1024, "messages": [{"role": "user", "content": "Say OK."}]}'

# 5. The control: a correct request.
send "5. Correct request" "$ANTHROPIC_API_KEY" "$GOOD"
