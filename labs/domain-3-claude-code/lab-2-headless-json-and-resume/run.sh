#!/usr/bin/env bash
# Lab 3.2 · Run Claude Code headless: JSON out, then resume.
# Run 1 asks a question with claude -p and saves one JSON object. A script reads the answer, the cost
# and the session_id from it. Run 2 continues the SAME session with --resume, so Claude remembers run 1.
set -euo pipefail
cd "$(dirname "$0")"
source ../../env.sh
mkdir -p out
cd project
FLAGS=(--model "$MODEL" --setting-sources project --strict-mcp-config --tools "Read,Glob" --allowedTools "Read,Glob" --max-turns 5 --output-format json)

echo "Run 1: a fresh headless session"
claude -p "Which delivered orders in data/orders.json are above the SGD 200 agent refund limit?" "${FLAGS[@]}" < /dev/null > ../out/run1.json
SESSION=$(python -c "import json; print(json.load(open('../out/run1.json'))['session_id'])")
echo "session_id: $SESSION"

echo
echo "Run 2: resume that session with a follow-up (no need to repeat the question)"
claude -p "For each of those orders, who must approve a refund?" --resume "$SESSION" "${FLAGS[@]}" < /dev/null > ../out/run2.json

cd ..
python - <<'PY'
import json
for n in (1, 2):
    d = json.load(open(f"out/run{n}.json"))
    print(f"\n--- run {n} · session {d['session_id']} · {d['num_turns']} turns · US${d['total_cost_usd']:.4f} · is_error={d['is_error']}")
    print(d["result"].strip())
same = json.load(open("out/run1.json"))["session_id"] == json.load(open("out/run2.json"))["session_id"]
print("\nCHECK:", "PASS run 2 continued the same session" if same else "FAIL run 2 started a new session")
PY
