#!/usr/bin/env python3
"""guard.py: a Claude Code PreToolUse hook that denies destructive Bash commands.

Claude Code runs it before every Bash call and sends the call as JSON on stdin:
    {"hook_event_name": "PreToolUse", "tool_name": "Bash", "tool_input": {"command": "..."}, ...}

To deny, it prints a JSON decision on stdout and exits 0:
    {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": "..."}}
With GUARD_MODE=exit2 it uses the other form: the reason on stderr and exit code 2.
To allow, it exits 0 with no output, so the normal permission rules decide.

A regex is one layer, not a wall: back it with permission deny rules, a sandbox and scoped credentials.
"""
import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

RULES = [
    (re.compile(r"\brm\s+(?:-\S+\s+)*-(?:[a-zA-Z]*[rR]|-recursive)"), "a recursive delete (rm -r, rm -rf)"),
    (re.compile(r"\brm\b[^|;&]*\*"), "a wildcard delete"),
    (re.compile(r"\bfind\b[^|;&]*\s-delete\b"), "find -delete"),
    (re.compile(r"\bgit\s+push\b[^|;&]*(?:\s--force(?:-with-lease)?\b|\s-f\b|\s\+\S)"), "a force-push"),
    (re.compile(r"\bgit\s+(?:reset\s+--hard|clean\s+-\S*f)"), "discarding uncommitted work"),
    (re.compile(r"\b(?:DROP|TRUNCATE)\s+(?:TABLE|DATABASE|SCHEMA)\b", re.I), "dropping or truncating a database object"),
    (re.compile(r"shutil\.rmtree|\brimraf\b"), "a recursive delete from a script"),
]


def log(cmd, decision, why):
    """Every decision is written down: the audit trail for 'authorized access monitoring'."""
    root = Path(os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd())
    path = root / ".claude" / "guard.log"
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a") as f:
        f.write(f"{datetime.now(timezone.utc):%Y-%m-%dT%H:%M:%SZ} {decision} {json.dumps(cmd)}{' (' + why + ')' if why else ''}\n")


def main():
    try:
        call = json.load(sys.stdin)
    except json.JSONDecodeError:
        print("guard.py could not read the hook input, so it blocks to be safe.", file=sys.stderr)
        sys.exit(2)                                   # fail closed
    if call.get("hook_event_name") != "PreToolUse" or call.get("tool_name") != "Bash":
        sys.exit(0)                                   # not ours: no decision
    cmd = (call.get("tool_input") or {}).get("command", "")
    why = next((what for rx, what in RULES if rx.search(cmd)), None)
    log(cmd, "deny" if why else "allow", why)
    if not why:
        sys.exit(0)
    reason = (f"Blocked by this project's hook: {why} is not allowed. Do not try another way to do it. "
              f"Tell the user the exact command you wanted to run, so they can decide and run it themselves.")
    if os.environ.get("GUARD_MODE") == "exit2":
        print(reason, file=sys.stderr)                # exit 2: stderr goes back to Claude
        sys.exit(2)
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": reason}}))
    sys.exit(0)


if __name__ == "__main__":
    main()
