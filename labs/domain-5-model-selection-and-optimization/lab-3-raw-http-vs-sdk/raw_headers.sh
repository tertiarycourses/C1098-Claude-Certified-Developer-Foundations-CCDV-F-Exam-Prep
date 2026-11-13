#!/usr/bin/env bash
# Lab 5.3 · The same call by hand: the HTTP status, the request-id and the rate-limit headers.
set -euo pipefail
cd "$(dirname "$0")"
source ../../env.sh                     # loads ANTHROPIC_API_KEY from labs/.env

mkdir -p out
status=$(curl -s https://api.anthropic.com/v1/messages \
  -H "x-api-key: $ANTHROPIC_API_KEY" \
  -H "anthropic-version: 2023-06-01" \
  -H "content-type: application/json" \
  -d '{"model": "claude-haiku-5-5", "max_tokens": 1024, "messages": [{"role": "user", "content": "In one sentence: what is a rate limit?"}]}' \
  -D out/headers.txt -o out/response.json -w "%{http_code}")

echo "HTTP status: $status"
echo "--- the response headers worth reading (all of them are in out/headers.txt) ---"
grep -i -E "^(request-id|anthropic-ratelimit-|retry-after|content-type)" out/headers.txt | sort
echo "--- the reply ---"
python -c "import json; r = json.load(open('out/response.json')); print(' '.join(b['text'] for b in r['content'] if b['type'] == 'text'))"
