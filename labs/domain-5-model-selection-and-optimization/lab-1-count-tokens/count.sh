#!/usr/bin/env bash
# Lab 5.1 · Count tokens before you pay for them, with curl.
# The count_tokens endpoint takes the same body as /v1/messages (no max_tokens) and is free to call.
set -euo pipefail
cd "$(dirname "$0")"
source ../../env.sh                     # loads ANTHROPIC_API_KEY from labs/.env

count() {   # count <label> <json body>
  local n
  n=$(curl -s https://api.anthropic.com/v1/messages/count_tokens \
    -H "x-api-key: $ANTHROPIC_API_KEY" \
    -H "anthropic-version: 2023-06-01" \
    -H "content-type: application/json" \
    -d "$2" | python -c "import json, sys; r = json.load(sys.stdin); print(r.get('input_tokens', r))")
  printf "%-46s %s input tokens\n" "$1" "$n"
}

count "1. One short question" \
  '{"model": "claude-haiku-5-5", "messages": [{"role": "user", "content": "Where is my tent?"}]}'

count "2. The same question, with a system prompt" \
  '{"model": "claude-haiku-5-5", "system": "You answer for the Kestrel Outfitters support desk. Be brief, friendly and accurate. Never promise a refund above SGD 200.", "messages": [{"role": "user", "content": "Where is my tent?"}]}'

count "3. The same again, plus one tool definition" \
  '{"model": "claude-haiku-5-5", "system": "You answer for the Kestrel Outfitters support desk. Be brief, friendly and accurate. Never promise a refund above SGD 200.", "tools": [{"name": "get_order", "description": "Look up a Kestrel order by its id (for example K-5003) and return its status and delivery date.", "input_schema": {"type": "object", "properties": {"order_id": {"type": "string"}}, "required": ["order_id"]}}], "messages": [{"role": "user", "content": "Where is my tent?"}]}'
