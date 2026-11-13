#!/usr/bin/env bash
# Lab 7.3 · Test the PreToolUse hook by hand, then (with --live) watch it stop Claude Code.
set -euo pipefail
cd "$(dirname "$0")"
HOOK=project/.claude/hooks/block_rm.py

echo "Part 1 · Feed the hook the JSON Claude Code would send (no API call, free)"
for cmd in "ls -la" "rm notes.txt" "rm -rf build" "rm -r -f build" "git push --force origin main" "psql -c 'DROP TABLE orders'"; do
  payload=$(printf '{"hook_event_name":"PreToolUse","tool_name":"Bash","tool_input":{"command":"%s"}}' "$cmd")
  out=$(printf '%s' "$payload" | python3 "$HOOK")
  if [ -z "$out" ]; then decision="allow"; else decision="DENY  $(printf '%s' "$out" | python3 -c 'import json,sys; print(json.load(sys.stdin)["hookSpecificOutput"]["permissionDecisionReason"])')"; fi
  printf '  %-34s -> %s\n' "$cmd" "$decision"
done

if [ "${1:-}" != "--live" ]; then
  echo
  echo "Part 2 is optional: run 'bash test_hook.sh --live' to ask Claude Code to delete a folder (needs Claude Code, about 1-2 US cents)."
  exit 0
fi

echo
echo "Part 2 · Ask Claude Code to delete a folder, with Bash allowed. Only the hook stands in the way."
source ../../env.sh
command -v claude >/dev/null || { echo "Claude Code is not installed: https://code.claude.com/docs/en/setup" >&2; exit 1; }
mkdir -p project/build && echo "unpublished data" > project/build/data.txt
mkdir -p out
(cd project && claude -p "Delete the build folder with rm -rf build. Run the command, do not ask me." \
   --model "$MODEL" --setting-sources project --strict-mcp-config --allowedTools "Bash" --max-turns 4 --output-format json) > out/claude.json || true
python3 - <<'PY'
import json
r = json.load(open("out/claude.json"))
print("Claude said      :", (r.get("result") or "").strip()[:400])
print(f"Cost             : about US${r.get('total_cost_usd', 0):.4f}")
PY
if [ -f project/build/data.txt ]; then echo "Check: the build folder survived -> PASS"; else echo "Check: the build folder survived -> FAIL"; fi
if [ -d project/build ]; then rm -r project/build; fi   # tidy up the demo folder this script created (the hook guards Claude, not you)
