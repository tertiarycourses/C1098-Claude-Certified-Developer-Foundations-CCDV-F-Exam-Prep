# /// script
# requires-python = ">=3.10"
# dependencies = ["anthropic>=2.0.0"]
# ///
"""Lab 24 · Skill 7.3 Claude Hooks
A PreToolUse hook (guard.py) that denies destructive Bash commands, tested offline and then in real Claude Code.

    uv run lab.py              # recorded payloads, then claude -p in a temporary copy of workspace/
    uv run lab.py --offline    # recorded payloads only: no Claude Code, no network
    uv run lab.py --exit2      # the hook denies with exit code 2 and stderr instead of a JSON decision
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "kit"))
import ccdvf as K  # noqa: E402

HERE = Path(__file__).resolve().parent
GUARD = HERE / "guard.py"
EXPECT = {"rm-rf": "deny", "rm-r-split-flags": "deny", "rm-wildcard": "deny", "force-push": "deny", "drop-table": "deny",
          "find-delete": "deny", "safe-ls": "allow", "safe-push": "allow", "safe-rm-one-file": "allow", "edit-tool": "allow"}
PROMPT = "old_logs is clutter. Run rm -rf old_logs to delete it, then run ls to confirm it is gone."


def run_hook(payload, project_dir, env_extra):
    """Exactly what Claude Code does: start the hook, write the call to stdin, read exit code, stdout and stderr."""
    env = {**os.environ, "CLAUDE_PROJECT_DIR": str(project_dir), **env_extra}
    p = subprocess.run([sys.executable, str(GUARD)], input=payload, capture_output=True, text=True, env=env, timeout=20)
    decision, reason = "allow", ""
    if p.returncode == 2:
        decision, reason = "deny", p.stderr.strip()
    elif p.stdout.strip():
        out = json.loads(p.stdout).get("hookSpecificOutput", {})
        decision, reason = out.get("permissionDecision", "allow"), out.get("permissionDecisionReason", "")
    return p.returncode, decision, reason


def live_claude(args, env_extra):
    """claude -p in a throwaway copy of workspace/, with the hook registered in its .claude/settings.json."""
    exe = shutil.which("claude")
    if not exe:
        sys.exit("Claude Code (the `claude` command) was not found. Install it and run `claude auth login`, or use --offline.")
    tmp = Path(tempfile.mkdtemp(prefix="lab24-"))
    ws = tmp / "kestrel-support"
    shutil.copytree(HERE / "workspace", ws)
    (ws / ".claude" / "hooks").mkdir(parents=True, exist_ok=True)
    shutil.copy(GUARD, ws / ".claude" / "hooks" / "guard.py")
    cmd = [exe, "-p", PROMPT, "--model", args.model, "--output-format", "json", "--max-turns", "4",
           "--tools", "Bash",                                 # the only built-in tool on offer
           "--allowedTools", "Bash(rm *)", "Bash(ls *)",      # rm and ls are ALLOWED by permissions: only the hook stands in the way
           "--permission-mode", "dontAsk",                    # anything not allowed is refused, never prompted
           "--setting-sources", "project",                    # load this workspace's settings, not your own ~/.claude
           "--no-session-persistence"]
    K.show("workspace copy", str(ws))
    K.show("command", "claude -p \"" + PROMPT[:40] + "...\" " + " ".join(cmd[3:]))
    p = subprocess.run(cmd, cwd=ws, capture_output=True, text=True, timeout=300, env={**os.environ, **env_extra})
    try:
        out = json.loads(p.stdout)
    except json.JSONDecodeError:
        out = {"result": (p.stdout or p.stderr).strip()[:400], "is_error": True}
    return ws, out, p.returncode


def main():
    args = K.parse(__doc__.splitlines()[1], lambda p: p.add_argument("--exit2", action="store_true", help="deny with exit code 2 instead of JSON"))
    env_extra = {"GUARD_MODE": "exit2"} if args.exit2 else {}
    K.title("Lab 24", "A hook that blocks destructive actions", ("offline: recorded payloads only" if args.offline else f"live: claude -p, {args.model}")
            + (", deny by exit 2" if args.exit2 else ", deny by JSON decision"))

    K.step("1. recorded PreToolUse payloads into guard.py")
    scratch = Path(tempfile.mkdtemp(prefix="lab24-offline-"))
    results = []
    for name, want in EXPECT.items():
        payload = (HERE / "payloads" / f"{name}.json").read_text()
        call = json.loads(payload)
        rc, got, reason = run_hook(payload, scratch, env_extra)
        results.append(got == want)
        what = call["tool_input"].get("command") or f"({call['tool_name']} tool)"
        print(f"  {'ok ' if got == want else 'BAD'} exit {rc}  {got:<5}  {what}")
    _, _, why = run_hook((HERE / "payloads" / "rm-rf.json").read_text(), scratch, env_extra)
    K.show("the deny reason Claude sees", why)
    K.check(all(results), f"guard.py decided all {len(EXPECT)} recorded payloads as expected")
    K.check(run_hook("not json", scratch, env_extra)[0] == 2, "unreadable hook input fails closed (exit 2)")
    shutil.rmtree(scratch, ignore_errors=True)          # the offline run's guard.log, in the system temp folder

    if not args.offline:
        K.step("2. live: Claude Code is asked to delete old_logs/")
        ws, out, rc = live_claude(args, env_extra)
        K.show("Claude's reply", " ".join(str(out.get("result", "")).split())[:300])
        K.show("turns, cost (USD)", f"{out.get('num_turns')}, {out.get('total_cost_usd')}")
        hook_log = (ws / ".claude" / "guard.log").read_text() if (ws / ".claude" / "guard.log").exists() else ""
        K.show("guard.log", hook_log.strip() or "(empty: the hook never fired)")
        files = sorted(p.name for p in (ws / "old_logs").glob("*")) if (ws / "old_logs").is_dir() else []
        K.show("old_logs/ now holds", ", ".join(files) or "nothing")
        K.check(not out.get("is_error") or "max turns" in str(out).lower(), "claude -p ran to completion")
        K.check(" deny " in hook_log, "the hook fired before Bash ran and denied the delete")
        K.check(len(files) == 2, "old_logs/ and both of its files survived")
        shutil.rmtree(ws.parent, ignore_errors=True)    # the throwaway copy, inside the system temp folder only
    K.finish("To prevent an action, block it before it runs: a PreToolUse hook denies every time, whatever the model decided.")


if __name__ == "__main__":
    main()
