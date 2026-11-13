# Lab 2.9 · Pin the model, version the prompt, log the request id

**Domain 2 · Applications and Integration · Skill 2.6 Configuration Management (4.1%)** · In class · about 10 minutes · Model: `claude-haiku-5-5`

Ticket triage gave different answers this week, but nobody changed the code. You move the model id and the prompt version into reviewed config, check the prompt file against its hash before every run, and log what answered each call.

## What you will learn

- Why the model id belongs in reviewed config, not in an environment variable someone can change.
- How to version a prompt: a new file and a version number for each change, and a hash check so an in-place edit can't slip through.
- What to log on every call: the model requested and served, the prompt version and hash, the request id and the usage.

## Files in this folder

| File | What it does |
|---|---|
| `config.toml` | The reviewed release config: the model id, the prompt version, its file and its SHA-256 |
| `prompts/triage-1.2.0.txt` | Version 1.2.0 of the triage prompt |
| `pinned_call.py` | Checks the prompt hash, triages three tickets, and appends one log line per call to `out/calls.jsonl` |

## Before you start

Finish the one-time setup in [labs/README.md](../../README.md): `uv` installed, the `.venv` created with the requirements, and your key in `labs/.env`. Then open a terminal in this folder and activate the environment:

```bash
cd labs/domain-2-applications-and-integration/lab-9-pin-and-log
source ../../.venv/bin/activate        # Windows PowerShell: ..\..\.venv\Scripts\Activate.ps1
```

## Steps

1. Open `config.toml`. The model id, the prompt version and the prompt's SHA-256 live here, and only change through review.

2. Run the triage with a model set in the shell: `MODEL=claude-opus-5-5 python pinned_call.py` (in PowerShell, set `$env:MODEL="claude-opus-5-5"` first).

```bash
MODEL=claude-opus-5-5 python pinned_call.py
```

What you should see: `Ignored MODEL=claude-opus-5-5`, then `verified`, three priorities (high, normal, low) with a request id each, and the last log line.

3. Open `out/calls.jsonl`. Each line names `model_requested`, `model_served`, `prompt_version`, `prompt_sha256` and `request_id`. With this log, "what changed this week?" has an answer.

4. Edit the prompt in place: add a word to any line of `prompts/triage-1.2.0.txt`, save it, and run `python pinned_call.py` again.

```bash
python pinned_call.py
```

What you should see: `BLOCKED: prompts/triage-1.2.0.txt was edited in place`, with the recorded and actual hashes. No call is made.

5. Undo your edit and run `python pinned_call.py --hash`. The hash matches `config.toml` again, so the next run is allowed.

## Run it

```bash
python pinned_call.py
python pinned_call.py --hash
```

## Change one thing

Release a new prompt version properly: copy the prompt to `prompts/triage-1.3.0.txt` and change a rule, then set `version`, `file` and `sha256` (from `python pinned_call.py --hash`) in `config.toml`. Run it: the log now shows 1.3.0, and going back to 1.2.0 is a one-line change in config.

## Check yourself

- Triage changed but the code didn't. The model comes from an environment variable with a default, and the prompt file is edited in place. What fixes it? *Pin the model and the prompt version (with its hash) in reviewed config, refuse a hash mismatch, and log both on every call.*
- Why log `request_id` as well as the model? *It identifies the exact call when you investigate a bad answer or contact Anthropic support.*

## Exam angle

An original exam-style question for this lab, written for this course from the exam guide. It is not a real exam item. Pick an answer before you read on.

Kestrel's ticket triage gave different priorities this week, though no code changed. The model id comes from an environment variable with a default, the prompt file is edited in place, and logs keep only the ticket and output. What fixes this?

- **A.** Run each request three times with the current settings and keep the majority priority, so one-off variation can't change triage.
- **B.** Add a header comment to the prompt file asking people not to edit it in place, and point them to a shared change log.
- **C.** Pin the model id and a prompt version with its hash in reviewed config, reject a hash mismatch, and log both per call.
- **D.** Point the environment variable at the newest model alias, so triage always gets the best answers and never runs on an old model.

**Answer: C.** Pinned in config, checked by hash and logged per call, the model and prompt can only change through a reviewed release you can trace and undo.

Why A fails: Voting smooths random variation but hides the real cause: a different model or prompt. Why B fails: A comment enforces nothing. A hash check does. Why D fails: Moves the model under you: the very change the question is about.

More practice: the full timed practice exam (53 items, 120 minutes) at https://exams.tertiaryinfotech.com/practice-exams/anthropic/anthropic-ccdv-foundations
