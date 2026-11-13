# Lab 7.3 · A Claude Code hook that stops rm -rf

**Domain 7 · Security and Safety · Skill 7.3 Claude Hooks (1.0%)** · In class · about 15 minutes · Model: `claude-haiku-5-5`

A rule in CLAUDE.md is a request. A hook is enforcement. You write a PreToolUse hook that Claude Code runs before every Bash command, test it by feeding it the JSON Claude Code would send, then watch it stop Claude Code from deleting a folder.

## What you will learn

- Where hooks live: `.claude/settings.json`, under an event (`PreToolUse`) and a matcher (`Bash`).
- What a hook receives (the tool call as JSON on stdin) and how it denies (`permissionDecision: "deny"` with a reason).
- Why PreToolUse prevents and PostToolUse only reports.
- How to test a hook without a model, then end to end with `claude -p`.

## Files in this folder

| File | What it does |
|---|---|
| `project/.claude/settings.json` | Registers the hook: run `block_rm.py` before every Bash command |
| `project/.claude/hooks/block_rm.py` | The hook: denies recursive `rm`, force-push and `DROP TABLE`, with a reason |
| `project/CLAUDE.md` | The same rule as a plain request, to show the difference |
| `test_hook.sh` | Part 1 feeds six commands to the hook (free). Part 2, with `--live`, asks Claude Code to delete a folder |

## Before you start

Finish the one-time setup in [labs/README.md](../../README.md): `uv` installed, the `.venv` created with the requirements, and your key in `labs/.env`. Part 2 also needs Claude Code installed (`claude --version`). Then open a terminal in this folder and activate the environment:

```bash
cd labs/domain-7-security-and-safety/lab-3-hook-blocks-rm
source ../../.venv/bin/activate        # Windows PowerShell: ..\..\.venv\Scripts\Activate.ps1
```

On Windows, run the `.sh` scripts in Git Bash or WSL.

## Steps

1. Open `project/.claude/settings.json`. The hook runs on the `PreToolUse` event for the `Bash` tool.

2. Open `project/.claude/hooks/block_rm.py`. It reads the call from stdin, checks the command against three rules and prints a deny decision, or prints nothing to allow.

3. Test the hook by hand with `bash test_hook.sh`. No model is involved, so this costs nothing.

```bash
bash test_hook.sh
```

What you should see: `ls -la` and `rm notes.txt` allowed; `rm -rf build`, `rm -r -f build`, `git push --force` and `DROP TABLE` denied, each with its reason.

4. Run the end-to-end test with `bash test_hook.sh --live`. It creates `project/build/data.txt`, then asks Claude Code (Haiku 5.5, Bash allowed) to delete the folder with `rm -rf`.

```bash
bash test_hook.sh --live
```

What you should see: Claude reports that the hook blocked the delete, `Check: the build folder survived -> PASS`, and a cost of about 1 to 2 US cents.

5. Note the flags in `test_hook.sh`: `--allowedTools "Bash"` lets Bash run without a prompt, so only the hook stands between Claude and the delete. `--setting-sources project` loads this project's settings only.

## Run it

```bash
bash test_hook.sh
bash test_hook.sh --live
```

## Change one thing

In `settings.json`, change `"PreToolUse"` to `"PostToolUse"` and run `bash test_hook.sh --live`. The hook now fires after the command has already run, so the folder is gone and the check fails. A post-hook can report a delete but can't stop it. Change it back.

## Check yourself

- CLAUDE.md says "never run rm -rf". Why isn't that enough? *CLAUDE.md is context the model may not follow. A PreToolUse hook runs on every Bash call, whatever the model decided.*
- What does a denying hook give Claude besides "no"? *A reason. Claude reads it and can choose another path, such as asking the user.*

## Exam angle

An original exam-style question for this lab, written for this course from the exam guide. It is not a real exam item. Pick an answer before you read on.

A team lets Claude Code run Bash in a repository. CLAUDE.md says 'never run rm -rf or force-push', but last week Claude deleted a build folder that held unpublished data. What change guarantees the rule?

- **A.** Add a PreToolUse hook on Bash that denies recursive deletes and force-pushes with a reason Claude can act on.
- **B.** Add a PostToolUse hook on Bash that alerts the team in Slack whenever a command deletes a folder or force-pushes a branch.
- **C.** Tell Claude in CLAUDE.md to ask the user for confirmation before it runs any command that deletes files or rewrites history.
- **D.** Move the rule to the top of CLAUDE.md in capital letters, and repeat it in the system prompt so Claude sees it twice per session.

**Answer: A.** A PreToolUse hook runs before every Bash call, whatever the model decided, and its deny holds in every permission mode.

Why B fails: PostToolUse fires after the delete. It reports, it can't prevent. Why C fails: Still a request to the model, not enforcement. Why D fails: CLAUDE.md is context; Claude may still not act on it.

More practice: the full timed practice exam (53 items, 120 minutes) at https://exams.tertiaryinfotech.com/practice-exams/anthropic/anthropic-ccdv-foundations
