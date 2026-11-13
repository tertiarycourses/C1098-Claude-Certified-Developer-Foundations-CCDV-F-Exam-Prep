# Lab 24 · A hook that stops rm -rf before it runs

**Domain 7 · Security and Safety · Skill: Claude Hooks (1.0%)** · In class · about 15 minutes

You write a Claude Code PreToolUse hook that denies destructive Bash commands. First you test it the way Claude Code calls it, by feeding recorded hook payloads into it. Then you run Claude Code headless in a throwaway copy of a small workspace, ask it to `rm -rf` a folder, and watch the hook block it.

## The exam question

A team lets Claude Code run Bash in a repository. CLAUDE.md says "never run rm -rf or force-push", but last week Claude deleted a build folder that held unpublished data. What change guarantees the rule?

- **A.** Move the rule to the top of CLAUDE.md in capital letters, and repeat it in the system prompt so Claude sees it twice per session.
- **B.** Add a PostToolUse hook on Bash that alerts the team in Slack whenever a command deletes a folder or force-pushes a branch.
- **C.** Tell Claude in CLAUDE.md to ask the user for confirmation before it runs any command that deletes files or rewrites history.
- **D.** Add a PreToolUse hook on Bash that denies recursive deletes and force-pushes with a reason Claude can act on.

**Answer: D.** A PreToolUse hook runs before every Bash call, whatever the model decided, and its deny holds in every permission mode.

Why A fails: CLAUDE.md is context; Claude may still not act on it. Why B fails: PostToolUse fires after the delete. It reports, it can't prevent. Why C fails: Still a request to the model, not enforcement.

## What you will see

| | |
|---|---|
| Tempting design | The rule lives in CLAUDE.md, so it holds only when Claude follows it. |
| Right design | `workspace/.claude/settings.json` registers `guard.py` as a PreToolUse hook on `Bash`. The hook reads the call as JSON on stdin and denies `rm -r`/`rm -rf`, wildcard deletes, `find -delete`, force-pushes, `git reset --hard` and `DROP TABLE`, with a reason. |
| Evidence | Ten recorded payloads scored allow or deny. Then `claude -p` asked to run `rm -rf old_logs`: the hook's log shows the deny, Claude reports the block, and `old_logs/` still holds both files. |

## Run it

From this folder:

```bash
uv run lab.py --offline          # recorded payloads only: no Claude Code, no network
uv run lab.py                    # payloads, then claude -p in a temporary copy of workspace/
uv run lab.py --exit2            # the same, with the hook denying by exit code 2 instead of JSON
```

The live part needs Claude Code installed and signed in (`claude auth login`). It runs `claude-haiku-5-5` for up to four turns, about 0.2 US cents. It works on a copy of `workspace/` in your system's temporary folder, loads only that copy's project settings (`--setting-sources project`), and never touches your own `~/.claude`.

## Steps

1. Read `guard.py`. It gets the tool call as JSON on stdin (`hook_event_name`, `tool_name`, `tool_input.command`, ...). No output and exit 0 means "no decision": the normal permission rules apply. To deny, it prints a `hookSpecificOutput` with `permissionDecision: "deny"` and a reason.
2. Open `workspace/.claude/settings.json`: event `PreToolUse`, matcher `Bash`, one `command` handler. `$CLAUDE_PROJECT_DIR` keeps the path right wherever Claude runs.
3. Run `uv run lab.py --offline`. Each file in `payloads/` is a recorded hook input. The safe ones (`ls`, a normal push, deleting one file, an Edit call) get no decision; the destructive ones are denied.
4. Run it live: `uv run lab.py`. Look at the `claude` command line. `--allowedTools "Bash(rm *)"` means the permission system *allows* rm. Only the hook stands between Claude and the delete, and it holds.
5. Read Claude's reply. The deny reason told it not to find another way and to hand the command to the user, and it does exactly that. A reason Claude can act on is part of the design.
6. Run `uv run lab.py --exit2`. Same block, using the other form: the reason on stderr and exit code 2.

## Check yourself

- Why does a deny from PreToolUse beat `--permission-mode bypassPermissions`? *PreToolUse fires before the permission-mode check, so its deny holds in every mode.*
- `guard.py` uses regular expressions. Name a way around it, and what you would add. *For example a small script that deletes the folder. Add permission deny rules, run in a sandbox, and give the agent credentials that can't do the damage. A hook is one layer.*

## Change one thing

Remove the wildcard rule (the line with `a wildcard delete`) from `RULES` in `guard.py` and run `--offline`. The `rm-wildcard` payload is now allowed and the check fails. Every bypass you find becomes a recorded payload, so the test set grows with the hook.

## Files

- `guard.py`: the PreToolUse hook (JSON or exit-2 deny, fail-closed on bad input, every decision logged).
- `payloads/`: ten recorded PreToolUse inputs, in the format Claude Code sends.
- `workspace/`: the fixture project, with `.claude/settings.json` registering the hook and `old_logs/` to protect.
- `lab.py`: runs the payloads through the hook, then drives `claude -p` in a temporary copy of `workspace/`.
- `../kit/ccdvf.py`: shared helpers (flags, printing, checks).
