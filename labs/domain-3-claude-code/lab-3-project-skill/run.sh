#!/usr/bin/env bash
# Lab 3.3 · Write a project skill and watch Claude use it.
# Claude Code finds skills in project/.claude/skills/. Only each skill's name and description sit in context
# until a request matches; then Claude loads the full SKILL.md (progressive disclosure).
# stream-json shows the init event (skills found) and each tool call, including the Skill call.
set -euo pipefail
cd "$(dirname "$0")"
source ../../env.sh
mkdir -p out
cd project
QUESTION="${1:-Can order K-5003 be refunded by a support agent?}"

claude -p "$QUESTION" --model "$MODEL" --setting-sources project --strict-mcp-config \
  --tools "Skill,Read,Glob" --allowedTools "Skill,Read,Glob" --max-turns 6 \
  --output-format stream-json --verbose < /dev/null > ../out/stream.jsonl

cd ..
python - <<'PY'
import json
skill_used = False
for line in open("out/stream.jsonl"):
    e = json.loads(line)
    if e.get("type") == "system" and e.get("subtype") == "init":
        print("Skills Claude Code found:", e.get("skills"))
    if e.get("type") == "assistant":
        for b in e["message"]["content"]:
            if b.get("type") == "tool_use":
                print("tool call:", b["name"], json.dumps(b["input"]))
                skill_used |= b["name"] == "Skill"
    if e.get("type") == "result":
        print(f"\n{e['result'].strip()}\n\n{e['num_turns']} turns · US${e['total_cost_usd']:.4f}")
print("CHECK:", "PASS Claude loaded the refund-check skill" if skill_used else "WARN Claude answered without loading the skill")
PY
