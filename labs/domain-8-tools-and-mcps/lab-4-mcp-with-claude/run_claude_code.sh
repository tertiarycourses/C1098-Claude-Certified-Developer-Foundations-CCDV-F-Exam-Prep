#!/usr/bin/env bash
# Lab 8.4 · The Lab 8.3 MCP server in Claude Code, run headless (claude -p).
# mcp.json tells Claude Code how to start the server; --allowedTools lets it call the tools without asking.
set -euo pipefail
cd "$(dirname "$0")"
source ../../env.sh                     # loads ANTHROPIC_API_KEY from labs/.env

python -c "import mcp" 2>/dev/null || { echo "Activate the labs environment first: source ../../.venv/bin/activate" >&2; exit 1; }
command -v claude >/dev/null || { echo "Claude Code is not installed: https://code.claude.com/docs/en/setup" >&2; exit 1; }

QUESTION="${1:-Is the 2-person tent in stock in Singapore, and what is the status of order K-5003? Answer in two sentences.}"
mkdir -p out
echo "Question: $QUESTION"
claude -p "$QUESTION" \
  --model "$MODEL" \
  --mcp-config mcp.json --strict-mcp-config \
  --allowedTools "mcp__kestrel__list_products,mcp__kestrel__check_stock,mcp__kestrel__lookup_order" \
  --setting-sources project \
  --output-format json > out/result.json

python - <<'PY'
import json
r = json.load(open("out/result.json"))
print("Answer :", r.get("result"))
print("Turns  :", r.get("num_turns"), "| cost about US$%.4f" % (r.get("total_cost_usd") or 0))
print("Full JSON result saved to out/result.json")
PY
