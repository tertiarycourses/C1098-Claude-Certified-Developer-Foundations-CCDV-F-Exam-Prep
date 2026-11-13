# Lab 3.2 · Run Claude Code headless: JSON out, then resume

**Domain 3 · Claude Code · Skill 3.1 Claude Code Operation (3.1%)** · In class · about 15 minutes · Model: `claude-haiku-5-5`

A nightly job needs Claude Code to answer a question, log the answer and the cost, and let someone ask a follow-up next morning in the same conversation. You build that with `claude -p`, JSON output and `--resume`.

## What you will learn

- `claude -p` runs Claude Code headless, with no one at the keyboard.
- `--output-format json` returns one object: `result`, `session_id`, `num_turns`, `total_cost_usd`, `is_error`.
- `--resume <session_id>` continues the same session with its full history.
- `--allowedTools` and `--max-turns` keep an unattended run inside clear limits.

## Files in this folder

| File | What it does |
|---|---|
| `project/CLAUDE.md` | Project instructions for the refund check |
| `project/data/orders.json`, `project/data/policy.md` | The Kestrel orders and policy |
| `run.sh` | Run 1 with `claude -p --output-format json`, reads the `session_id`, then run 2 with `--resume`, and checks both share the session |

## Before you start

Finish the one-time setup in [labs/README.md](../../README.md). This lab also needs Claude Code:

- Mac, Linux or WSL: `curl -fsSL https://claude.ai/install.sh | bash`. On Windows, follow https://code.claude.com/docs/en/setup. Check with `claude --version`.
- With `ANTHROPIC_API_KEY` set (the script loads it from `labs/.env`), `claude -p` bills that API key. Each run costs well under one US cent on Haiku 5.5.

Then open a terminal in this folder and activate the environment:

```bash
cd labs/domain-3-claude-code/lab-2-headless-json-and-resume
source ../../.venv/bin/activate        # Windows PowerShell: ..\..\.venv\Scripts\Activate.ps1
```

On Windows, run the `.sh` scripts in Git Bash or WSL.

## Steps

1. Open `run.sh` and find `FLAGS`: the model, `--tools "Read,Glob"` (only these built-in tools exist), `--allowedTools` (run them without asking), `--max-turns 5` and `--output-format json`.

2. Run the two-step job with `bash run.sh`.

```bash
bash run.sh
```

What you should see: run 1 lists the delivered orders above SGD 200 (K-5003, K-5005, K-5007). Run 2 answers "who must approve" without restating which orders. Both runs show the same session id, and the last line is `CHECK: PASS`.

3. Open `out/run1.json` and find `session_id`, `total_cost_usd`, `num_turns` and `is_error`. These are the fields a nightly job writes to its log.

4. Find the line in `run.sh` that reads `session_id` with Python. A script never parses the answer text to find these values.

5. Note that run 2's question ("For each of those orders...") only makes sense because `--resume` brought back run 1's history.

## Run it

```bash
bash run.sh
```

## Change one thing

In `run.sh`, delete `--resume "$SESSION"` from run 2 and run again. Run 2 starts a new session, doesn't know which orders "those orders" means, and the check prints `FAIL`. Put it back.

## Check yourself

- Where does a script find the cost of a headless run? *In the `total_cost_usd` field of the `--output-format json` result. Plain text output has no cost field.*
- How do you continue yesterday's run instead of starting over? *`claude -p "<follow-up>" --resume <session_id>`, using the id saved from the JSON output.*

## Exam angle

An original exam-style question for this lab, written for this course from the exam guide. It is not a real exam item. Pick an answer before you read on.

A nightly job runs Claude Code to check refund requests. A script must record the answer and the cost of each run, and next morning a person may ask a follow-up in the same conversation. Which approach fits?

- **A.** Run claude -p --output-format json, log result, total_cost_usd and session_id, then use --resume <session_id>.
- **B.** Run claude interactively each night, and have an operator copy the answer and the /cost figure into the log by hand.
- **C.** Run claude -p with the default text output, and parse the answer and the cost out of the printed text with a regex.
- **D.** Run claude -p --output-format json for the log, then next morning start a fresh session and paste the first answer in.

**Answer: A.** -p runs headless; JSON output gives the answer, cost, turn count and session id in one object; --resume continues that session with its history.

Why B fails: Needs a person at the terminal every night, so it isn't automatable. Why C fails: Text output carries no cost field to parse. Why D fails: Loses the history and pays to rebuild part of it.

More practice: the full timed practice exam (53 items, 120 minutes) at https://exams.tertiaryinfotech.com/practice-exams/anthropic/anthropic-ccdv-foundations
