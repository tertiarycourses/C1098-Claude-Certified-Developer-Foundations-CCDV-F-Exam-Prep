# Lab 10 · Pin models, version prompts

**Domain 2 · Applications and Integration · Skill: Configuration Management (4.1%)** · In class · about 15 minutes

Kestrel's triage prompt and model live in reviewed config. You watch a stray shell variable try to change the model, a teammate edit the prompt in place, and a proper release ship the next version, and you read the call log that records it all.

## The exam question

Kestrel's ticket triage gave different priorities this week, though no code changed. The model id comes from an environment variable with a default, the prompt file is edited in place, and logs keep only the ticket and output. What fixes this?

- **A.** Pin the model id and a prompt version with its content hash in reviewed config, reject a hash mismatch, and log both per call.
- **B.** Run each request three times with the current settings and keep the majority priority, so one-off variation can't change triage.
- **C.** Add a header comment to the prompt file asking people not to edit it in place, and point them to a shared change log.
- **D.** Point the environment variable at the newest model alias, so triage always gets the best answers and never runs on an old model.

**Answer: A.** Pinned in config, checked by hash and logged per call, the model and prompt can only change through a reviewed release you can trace and undo.

Why B fails: Voting smooths random variation but hides the real cause: a different model or prompt. Why C fails: A comment enforces nothing. A hash check does. Why D fails: Moves the model under you: the very change the question is about.

## What you will see

| | |
|---|---|
| Tempting design | The model comes from an environment variable and the prompt is edited in place, so nobody can say what changed. |
| Right design | `config.json` pins `claude-haiku-5-5` and `triage@1.0.0` with its SHA-256; the hash is checked before every run; each call logs model, version, hashes and request id. |
| Evidence | `KESTREL_MODEL=claude-sonnet-5-5` ignored; the in-place edit blocked before any call; `config.next.json` ships `triage@1.1.0`; the log shows two releases. `--naive` shows three outputs from two models and two prompts that the log can't tell apart. |

## Run it

From this folder:

```bash
uv run lab.py --offline          # scripted replies: free, no sign-in
uv run lab.py                    # live, pinned
uv run lab.py --naive            # live, unpinned
```

Live runs need `ant auth login` once (see [the labs README](../README.md)). A pinned run costs under 0.01 US cents; `--naive` makes one call on Sonnet and costs about 0.08 US cents. The model comes from `config.json`, so `--model` is ignored here on purpose. The lab edits a throwaway copy of `prompts/` in a temp folder, never your lab folder.

## Steps

1. Open `config.json` and `config.next.json`. The second is the reviewed change: a new version, a new path and a new hash.
2. Run `uv run lab.py --offline`. Step 1 says the shell's `KESTREL_MODEL` is ignored. Step 2 is blocked by the hash.
3. Find `load_pinned()`. The hash check runs before any call. It normalises line endings, so a Windows checkout hashes the same.
4. Find `run()`. Compare the record the right design logs with the one the naive design logs.
5. Run it live, then with `--naive`, and open both `calls.jsonl` files the lab prints.

## Check yourself

- Current model ids such as `claude-haiku-5-5` have no date. Are they pinned? *Yes: from the 4.6 generation on, every id is a pinned snapshot. Drift comes from where the id is chosen: a shell, a default, someone's settings.*
- A teammate needs a prompt change today. What is the smallest correct path? *A new file with a new version, its hash in config, the eval set run on it, and a reviewed commit.*

## Change one thing

Compute the hash of `prompts/triage-1.0.0.md` yourself (`shasum -a 256 prompts/triage-1.0.0.md`) and compare it with `config.json`. Then add one space to the file and run the lab: what blocks it? Undo the space afterwards.

## Files

- `lab.py`: the pinned loader, the hash check, the call log and the naive path.
- `config.json`, `config.next.json`: the live release and the reviewed next release.
- `prompts/`: `triage-1.0.0.md` and `triage-1.1.0.md`.
