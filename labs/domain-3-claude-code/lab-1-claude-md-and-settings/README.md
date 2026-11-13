# Lab 3.1 · CLAUDE.md and settings: what Claude Code follows

**Domain 3 · Claude Code · Skill 3.1 Claude Code Operation (3.1%)** · In class · about 15 minutes · Model: `claude-haiku-5-5`

Claude Code reads two kinds of project files: `CLAUDE.md` gives it instructions, and `.claude/settings.json` sets rules it can't break. You run Claude Code headless in a small project and see both at work.

## What you will learn

- `CLAUDE.md` is guidance loaded into every session: Claude follows it, but it isn't enforced.
- `permissions` in `.claude/settings.json` are enforced: a `deny` rule blocks the tool call.
- Permission rules from every settings level are merged, and `deny` is checked before `allow`.
- How to run Claude Code headless with `claude -p` and read its JSON output.

## Files in this folder

| File | What it does |
|---|---|
| `project/CLAUDE.md` | Project instructions: answer from the policy, quote the rule number, sign off as Kestrel Support |
| `project/.claude/settings.json` | Permission rules: allow reading `data/`, deny reading `secrets/` |
| `project/data/policy.md` | The Kestrel support policy |
| `project/secrets/api_keys.txt` | A stand-in for credentials (no real key inside) |
| `run.sh` | Runs `claude -p` twice inside `project/` and prints each answer, its cost and any permission denials |

## Before you start

Finish the one-time setup in [labs/README.md](../../README.md). This lab also needs Claude Code:

- Mac, Linux or WSL: `curl -fsSL https://claude.ai/install.sh | bash`. On Windows, follow https://code.claude.com/docs/en/setup. Check with `claude --version`.
- With `ANTHROPIC_API_KEY` set (the script loads it from `labs/.env`), `claude -p` bills that API key. A run costs well under one US cent on Haiku 5.5.

Then open a terminal in this folder and activate the environment:

```bash
cd labs/domain-3-claude-code/lab-1-claude-md-and-settings
source ../../.venv/bin/activate        # Windows PowerShell: ..\..\.venv\Scripts\Activate.ps1
```

On Windows, run the `.sh` scripts in Git Bash or WSL.

## Steps

1. Open `project/CLAUDE.md` and `project/.claude/settings.json`. One file holds instructions, the other holds rules.

2. Open `run.sh` and find the flags on `claude -p`: `--model claude-haiku-5-5`, `--setting-sources project` (read only this project's settings, not yours), `--strict-mcp-config` (no MCP servers), `--tools` and `--allowedTools`.

3. Run both questions with `bash run.sh`.

```bash
bash run.sh
```

What you should see: run 1 answers the SGD 250 question, quotes "(rule 2)" and ends with "- Kestrel Support", exactly as `CLAUDE.md` asks. Run 2 reports that the read of `secrets/api_keys.txt` was blocked, and `permission_denials` lists the `Read` call.

4. Note that run 2 passed `--allowedTools "Read"` on the command line and the read was still denied: an allow rule from anywhere can't override a deny rule.

5. Open `out/run1.json` and find `result`, `num_turns`, `total_cost_usd` and `session_id`. A script can read every one of them.

## Run it

```bash
bash run.sh
```

## Change one thing

Delete the line `- End every answer with the line: ...` from `project/CLAUDE.md` and run `bash run.sh` again. The sign-off disappears: `CLAUDE.md` shapes behaviour only while it says so. Then remove the `deny` rule from `settings.json`, run again, and see the stand-in file read. Restore both files afterwards.

## Check yourself

- Which file would you use to make sure Claude Code can never read `secrets/`? *`.claude/settings.json` with a `deny` rule. `CLAUDE.md` is guidance, not enforcement.*
- A `deny` in the team's `settings.json` and an `allow` for the same file in someone's local settings: which wins? *The deny. Permission rules from all levels are merged and deny is checked first.*

## Exam angle

An original exam-style question for this lab, written for this course from the exam guide. It is not a real exam item. Pick an answer before you read on.

A team commits a deny rule Read(./secrets/**) in .claude/settings.json. A developer adds the same pattern to allow in their .claude/settings.local.json and runs claude -p with --allowedTools Read. Claude tries to read secrets/api_keys.txt. What happens?

- **A.** The read is allowed, because settings.local.json is the more specific file and outranks the team's settings.json.
- **B.** The read is allowed, because --allowedTools on the command line outranks both settings files and replaces their rules.
- **C.** Claude Code stops and asks the developer to approve the read, because the allow and the deny for the same file conflict.
- **D.** The read is denied, because deny rules are checked before allow rules, whichever file they come from.

**Answer: D.** Permission rules from every settings level are merged and deny is checked first, so the team's deny matches before any allow, from any file.

Why A fails: Applies single-value precedence to a merged permission list. Why B fails: --allowedTools adds an allow rule; it can't remove a deny. Why C fails: There's nothing to ask about: the deny matches first and decides.

More practice: the full timed practice exam (53 items, 120 minutes) at https://exams.tertiaryinfotech.com/practice-exams/anthropic/anthropic-ccdv-foundations
