# Lab 12 · Run a project skill headless, then pick the session up again

**Domain 3 · Claude Code · Skill: Claude Code Operation (3.1%)** · Self-practice · about 15 minutes

The fixture project in `workspace/` has a skill (`.claude/skills/refund-check/`) and a subagent (`.claude/agents/policy-checker.md`). You run the skill with `claude -p`, parse the JSON result the way a CI script would, resume the same session by id, and read a stream of events.

## The exam question

A nightly job runs Claude Code to check refund requests. A script must record the answer and the cost of each run, and next morning a person may ask a follow-up question in the same conversation. Which approach fits?

- **A.** Run `claude` interactively each night, and have an operator copy the answer and the `/cost` figure into the log by hand.
- **B.** Run `claude -p --output-format json`, log `result`, `total_cost_usd` and `session_id`, then continue with `--resume <session_id>`.
- **C.** Run `claude -p` with the default text output, and parse the answer and the cost out of the printed text with a regex.
- **D.** Run `claude -p --output-format json` for the log, then next morning start a fresh session and paste the first answer in.

**Answer: B.** `-p` runs headless; JSON output gives the answer, cost, turn count and session id in one object; `--resume` continues that session with its full history.

Why A fails: Needs a person at the terminal every night, so it isn't automatable. Why C fails: Text output carries no cost field to parse. Why D fails: Loses the history and pays to rebuild part of it.

## What you will see

| | |
|---|---|
| Tempting design | Scrape text output, and start a fresh session for every follow-up. |
| Right design | `--output-format json` for one parseable result, `stream-json` (with `--verbose`) for events as they happen, `--resume <session_id>` to continue. |
| Evidence | The result fields, the same `session_id` after resuming, and the `init` event listing the project skill and subagent that Claude Code discovered. |

## Run it

From this folder:

```bash
uv run lab.py --offline     # recorded output in samples/, same parsing code
uv run lab.py               # three live claude -p runs in a temp copy of workspace/
```

Live runs need Claude Code installed and signed in (`claude auth login`). The three runs cost about 0.7 US cents on `claude-haiku-5-5`. The first two keep a session transcript so that `--resume` can find it; the third uses `--no-session-persistence`.

## Steps

1. Open `workspace/.claude/skills/refund-check/SKILL.md`. The frontmatter `name` and `description` are all Claude sees at startup. The body, and `reference/policy-limits.md`, load only when the skill runs. That is progressive disclosure.
2. Open `workspace/.claude/agents/policy-checker.md`. A subagent definition: its own prompt, `tools: Read` only, and a model. It runs in its own context window when Claude delegates to it.
3. Run `uv run lab.py --offline` and read step 1: the fields a script needs, straight from the JSON.
4. Run it live. In step 1, typing `/refund-check K-5003` runs the skill as a slash command. Claude reads the orders file and the reference file, then answers in three lines.
5. Step 2 resumes the session by id and asks which order was checked. Step 3 prints the event types of a stream: `system/init` first, `result` last.

## Check yourself

- What does `claude -p` change? *It runs one prompt non-interactively and exits. There's no trust dialog, so only use it on code you trust (or use `--bare`, which skips project hooks, skills, CLAUDE.md and MCP discovery).*
- A checklist should run only when a person types `/name`, never on Claude's own initiative. What do you add to its SKILL.md? *`disable-model-invocation: true` in the frontmatter.*

## Change one thing

In a copy of `workspace/`, run the subagent as the session's own agent:
`claude -p "Is a SGD 150 refund on a defective item delivered 10 days ago allowed?" --agent policy-checker --output-format json --model claude-haiku-5-5 --tools Read --allowedTools Read --max-turns 4`.
The answer should name a rule number, in one line, as its definition asks.

## Files

- `lab.py`: frontmatter parsing, the three headless runs and the checks.
- `workspace/`: the fixture project (skill, reference file, subagent, CLAUDE.md, orders).
- `samples/`: trimmed real `claude -p` output for `--offline`.
- `../kit/ccdvf.py`: shared helpers.
