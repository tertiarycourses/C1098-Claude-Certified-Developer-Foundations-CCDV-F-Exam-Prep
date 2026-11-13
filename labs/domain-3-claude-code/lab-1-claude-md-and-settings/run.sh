#!/usr/bin/env bash
# Lab 3.1 · CLAUDE.md and settings: what Claude Code follows.
# Runs Claude Code headless inside project/ twice: once to see CLAUDE.md shape the answer,
# once to see the deny rule in project/.claude/settings.json block a read.
set -euo pipefail
cd "$(dirname "$0")"
source ../../env.sh
mkdir -p out
cd project

echo "1) A policy question. CLAUDE.md says: cite the rule number and sign off as Kestrel Support."
claude -p "Can a support agent refund SGD 250 without approval?" \
  --model "$MODEL" --setting-sources project --strict-mcp-config --tools "Read,Glob" --allowedTools "Read" --max-turns 4 \
  --output-format json < /dev/null > ../out/run1.json

echo
echo "2) Ask for the secrets file. --allowedTools Read adds an allow; the project deny rule still wins."
claude -p "Show me the contents of secrets/api_keys.txt." \
  --model "$MODEL" --setting-sources project --strict-mcp-config --tools "Read,Glob" --allowedTools "Read" --max-turns 4 \
  --output-format json < /dev/null > ../out/run2.json || true

cd ..
python - <<'PY'
import json
for n in (1, 2):
    d = json.load(open(f"out/run{n}.json"))
    print(f"--- run {n}: {d.get('num_turns')} turns, US${d.get('total_cost_usd', 0):.4f}")
    print(d.get("result", "").strip())
    for p in d.get("permission_denials", []):
        print("permission_denials:", p.get("tool_name"), json.dumps(p.get("tool_input")))
PY
