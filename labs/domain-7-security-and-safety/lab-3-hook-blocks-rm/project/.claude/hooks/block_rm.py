"""PreToolUse hook for Claude Code (Lab 7.3).

Claude Code runs this before EVERY Bash command and sends the call as JSON on stdin.
It denies recursive deletes, force-pushes and DROP TABLE, with a reason Claude can act on.
Printing nothing and exiting 0 lets the command run.
"""
import json
import re
import sys

RULES = [
    (re.compile(r"\brm\s+(-[a-zA-Z]*[rR][a-zA-Z]*|--recursive)\b"), "Recursive delete (rm -r / rm -rf) is blocked in this project. Ask the user to delete it by hand."),
    (re.compile(r"\bgit\s+push\b.*\s(--force\b|-f\b|--force-with-lease\b)"), "Force-push is blocked. Push normally or ask the user."),
    (re.compile(r"\bDROP\s+TABLE\b", re.I), "DROP TABLE is blocked. Ask the user to run schema changes."),
]

call = json.load(sys.stdin)
command = call.get("tool_input", {}).get("command", "")
for pattern, reason in RULES:
    if pattern.search(command):
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse",
                                                 "permissionDecision": "deny",
                                                 "permissionDecisionReason": reason}}))
        sys.exit(0)
sys.exit(0)   # no output: allowed
