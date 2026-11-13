#!/usr/bin/env bash
# Lab 2.4 · Stream a reply with curl: "stream": true turns the response into server-sent events.
set -euo pipefail
cd "$(dirname "$0")"
source ../../env.sh

mkdir -p out
# -N switches off curl's buffering so each event prints the moment it arrives.
curl -s -N https://api.anthropic.com/v1/messages \
  -H "x-api-key: $ANTHROPIC_API_KEY" \
  -H "anthropic-version: 2023-06-01" \
  -H "content-type: application/json" \
  -d '{
    "model": "'"$MODEL"'",
    "max_tokens": 1024,
    "stream": true,
    "output_config": {"effort": "low"},
    "system": "You write for the Kestrel Outfitters support desk.",
    "messages": [{"role": "user", "content": "In three short sentences, tell a customer how to dry a wet down sleeping bag."}]
  }' | tee out/events.txt | grep "^event:" | uniq -c

echo "--- every event type above, in arrival order (count, name). The raw stream is in out/events.txt ---"
echo "First text delta:"
grep -m1 '"text_delta"' out/events.txt
