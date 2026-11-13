# Lab 11 · Which rules does Claude Code actually follow?

**Domain 3 · Claude Code · Skill: Claude Code Operation (3.1%)** · In class · about 15 minutes

A small Kestrel project in `workspace/` has a CLAUDE.md, a personal CLAUDE.local.md, a path-scoped rule, a subfolder CLAUDE.md, a shared `.claude/settings.json` and a personal `.claude/settings.local.json`. A short resolver in `lab.py` works out what loads and which setting wins. Then headless Claude Code, run in a throwaway copy, proves it.

## The exam question

A team commits `.claude/settings.json` with the deny rule `Read(./data/raw_export.csv)`. A developer adds `Read(./data/raw_export.csv)` to `allow` in their own `.claude/settings.local.json`, then runs `claude -p` with `--allowedTools Read`. Claude tries to read the file. What happens?

- **A.** The read is allowed, because `settings.local.json` is the more specific file and outranks the team's `settings.json`.
- **B.** The read is allowed, because `--allowedTools` on the command line outranks both settings files and replaces their rules.
- **C.** The read is denied, because deny rules are checked before allow rules, whichever file they come from.
- **D.** Claude Code stops and asks the developer to approve the read, because the allow and the deny for the same file conflict.

**Answer: C.** Precedence decides single values such as `model`. Permission rules from every level are merged and checked deny first, so the team's deny matches before any allow.

Why A fails: Applies single-value precedence to a merged permission list. Why B fails: `--allowedTools` adds an allow rule; it can't remove a deny. Why D fails: There's nothing to ask about: the deny matches first and decides.

## What you will see

| | |
|---|---|
| Tempting idea | The most personal or most recent file wins every setting, and CLAUDE.md files override each other the same way. |
| What really happens | CLAUDE.md files all load and add up; a subfolder CLAUDE.md and a path-scoped rule load only when Claude works there. In settings, the highest level wins a single value, permission lists merge, and deny wins. |
| Evidence | The resolver's table, then `claude -p --output-format json`: the answer lists the project rules (not the subfolder one), and `permission_denials` shows the blocked Read. |

## Run it

From this folder:

```bash
uv run lab.py --offline     # resolver + recorded claude -p output (no Claude Code needed)
uv run lab.py               # resolver + two live claude -p runs in a temp copy of workspace/
uv run lab.py --touch src/refunds/refund.py
```

Live runs need Claude Code installed and signed in (`claude auth login`). The two runs cost about 0.25 US cents on `claude-haiku-5-5`. They run in a temporary folder, with `--setting-sources project,local` so your own `~/.claude` settings and hooks stay out of the experiment, and `--no-session-persistence`.

## Steps

1. Run `uv run lab.py --offline`. Read the first block: four CLAUDE.md files load at launch (the managed and user ones are stand-ins in `simulated/`). Then two more load once Claude touches `src/refunds/refund.py`.
2. Open `workspace/.claude/settings.json` and `settings.local.json`. Predict the model and each of the six permission verdicts before you read the resolver's table.
3. Find `decide()` in `lab.py`. Three loops, in the order deny, ask, allow. That order is the whole rule.
4. Run it live. The first run uses `--tools ""`, so Claude can only report what was loaded into its context. The second asks it to read `data/raw_export.csv`: look for the entry in `permission_denials`.
5. Read the stderr of a live run by hand if you like (`claude -p ... --output-format json` in a copy of `workspace/`). Claude Code warns that it ignores the **allow** entries of an untrusted project's `settings.json` in headless mode. The **deny** entries still apply. Deny is the safe direction.

## Check yourself

- Root and subfolder CLAUDE.md files give different test commands. Which wins? *Neither overrides the other. Both are loaded, and Claude may follow either. Fix the contradiction.*
- Where does a personal setting that must stay out of git belong? *`.claude/settings.local.json` (or `CLAUDE.local.md` for instructions). The shared `.claude/settings.json` is committed for the team.*

## Change one thing

Delete `"Read(./data/raw_export.csv)"` from the `deny` list in `workspace/.claude/settings.json` and rerun `--offline`. The resolver now allows the read through the local file's allow rule. (The recorded live output in `samples/` won't change; rerun live to see the real verdict.) Put it back afterwards.

## Files

- `lab.py`: the resolver (CLAUDE.md loading and settings precedence) and the headless runs.
- `workspace/`: the fixture project, copied to a temp folder for each live run.
- `simulated/`: stand-ins for `~/.claude/` and the managed policy, read only by the resolver. The live runs never touch your real `~/.claude`.
- `samples/`: trimmed real `claude -p --output-format json` results, used by `--offline`.
- `../kit/ccdvf.py`: shared helpers.
