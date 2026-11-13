# Lab 3.3 · Write a project skill and watch Claude use it

**Domain 3 · Claude Code · Skill 3.1 Claude Code Operation (3.1%)** · Self-practice · about 15 minutes · Model: `claude-haiku-5-5`

A skill is a folder with a `SKILL.md` file that teaches Claude Code one repeatable job. You write a refund-check skill for the Kestrel project and watch Claude find it, load it and answer in its format.

## What you will learn

- Where project skills live: `.claude/skills/<name>/SKILL.md`.
- Why the `description` matters: only the name and description sit in context until a request matches.
- Progressive disclosure: Claude loads the full instructions only when it uses the skill.
- How to see the skills Claude Code found and the `Skill` tool call in `stream-json` output.

## Files in this folder

| File | What it does |
|---|---|
| `project/.claude/skills/refund-check/SKILL.md` | The skill: frontmatter (`name`, `description`) and the steps and table format for a refund decision |
| `project/data/orders.json`, `project/data/policy.md` | The Kestrel orders and policy the skill reads |
| `run.sh` | Runs `claude -p` with `--output-format stream-json`, then prints the skills found, each tool call and the answer |

## Before you start

Finish the one-time setup in [labs/README.md](../../README.md). This lab also needs Claude Code:

- Mac, Linux or WSL: `curl -fsSL https://claude.ai/install.sh | bash`. On Windows, follow https://code.claude.com/docs/en/setup. Check with `claude --version`.
- With `ANTHROPIC_API_KEY` set (the script loads it from `labs/.env`), `claude -p` bills that API key. A run costs well under one US cent on Haiku 5.5.

Then open a terminal in this folder and activate the environment:

```bash
cd labs/domain-3-claude-code/lab-3-project-skill
source ../../.venv/bin/activate        # Windows PowerShell: ..\..\.venv\Scripts\Activate.ps1
```

On Windows, run the `.sh` scripts in Git Bash or WSL.

## Steps

1. Open `project/.claude/skills/refund-check/SKILL.md`. The frontmatter `description` says when to use the skill; the body says how.

2. Run the default question ("Can order K-5003 be refunded by a support agent?") with `bash run.sh`.

```bash
bash run.sh
```

What you should see: `refund-check` first in the list of skills found (Claude Code's built-in skills follow it), a `Skill` call for `refund-check`, two `Read` calls, then the answer as the skill's table with the verdict "Supervisor must approve". The last line is `CHECK: PASS`.

3. Ask a question the skill doesn't cover: `bash run.sh "What is Kestrel's policy on personal data?"`.

```bash
bash run.sh "What is Kestrel's policy on personal data?"
```

What you should see: no `Skill` call, an answer read straight from the policy, and `CHECK: WARN`, because the request didn't match the skill's description.

4. Open `out/stream.jsonl` and find the `init` event. It lists the skills, tools and model for the session before any work starts.

## Run it

```bash
bash run.sh
bash run.sh "Which of K-5001 and K-5005 can an agent refund?"
```

## Change one thing

Change the skill's `description` to "Formats sales reports." and run `bash run.sh` again. Claude no longer matches the refund question to the skill, so the table format disappears. The description decides when a skill loads. Restore it afterwards.

## Check yourself

- What is in Claude's context before a skill is used? *Only its name and description. The full `SKILL.md` loads when Claude invokes it.*
- When would you use a skill rather than `CLAUDE.md`? *For a repeatable procedure needed only sometimes. `CLAUDE.md` loads into every session, so keep it for rules that always apply.*

## Exam angle

An original exam-style question for this lab, written for this course from the exam guide. It is not a real exam item. Pick an answer before you read on.

Kestrel's support engineers often ask Claude Code whether an order can be refunded, and want the answer in the same table every time. The procedure is only needed for refund questions. Where should the team put it?

- **A.** In the project's CLAUDE.md, so the refund procedure and table are loaded into every Claude Code session in the repository.
- **B.** In each engineer's personal prompt notes, pasted into the conversation whenever a refund question comes up.
- **C.** In a project skill, .claude/skills/refund-check/SKILL.md, whose description says when to use it.
- **D.** In a PreToolUse hook that rewrites every answer Claude Code produces into the refund table before it is shown.

**Answer: C.** A skill packages a repeatable procedure. Only its name and description stay in context until a request matches; then the full SKILL.md loads.

Why A fails: CLAUDE.md loads into every session, so a procedure needed only sometimes costs context everywhere. Why B fails: Manual and inconsistent: nothing is shared with the team or versioned with the project. Why D fails: PreToolUse hooks run before tool calls; they gate actions, they don't format answers.

More practice: the full timed practice exam (53 items, 120 minutes) at https://exams.tertiaryinfotech.com/practice-exams/anthropic/anthropic-ccdv-foundations
