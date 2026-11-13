# Lab 7.4 · Find the leaked key, then keep keys out

**Domain 7 · Security and Safety · Skill 7.4 Identity, Secrets, and Key Management (1.6%)** · Self-practice · about 10 minutes · Model: `claude-haiku-5-5`

A small support app in `sample_app/` has an API key in its code, its settings and its notes. Every one of these keys is fake. You scan for them, find the `.gitignore` gap, fix the app so it reads the key from the environment, and prove that your own key works without ever being printed.

## What you will learn

- Where keys leak: source code, committed config files and documentation.
- The fix: the key lives in a git-ignored `.env` file (or a secrets manager), and the SDK reads `ANTHROPIC_API_KEY` from the environment.
- What to do first when a real key leaks: revoke and rotate it, because deleting the line leaves it in git history.
- How to check that a credential works without displaying it.

## Files in this folder

| File | What it does |
|---|---|
| `scan_secrets.py` | Scans a folder for Anthropic keys (masked in the output), checks `.gitignore` for `.env`, and proves your key works with a free `count_tokens` call |
| `sample_app/app.py` | The leaky app: a FAKE key hard-coded in source |
| `sample_app/settings.json`, `sample_app/NOTES.md` | Two more FAKE keys, in config and in docs |
| `sample_app/.gitignore` | Ignores `__pycache__/` but not `.env`: the gap |
| `sample_app/.env.example` | The safe pattern: a placeholder anyone can copy to `.env` |
| `sample_app/app_fixed.py` | The fix: no key in the code, `load_dotenv()` plus `anthropic.Anthropic()` |

## Before you start

Finish the one-time setup in [labs/README.md](../../README.md): `uv` installed, the `.venv` created with the requirements, and your key in `labs/.env`. Then open a terminal in this folder and activate the environment:

```bash
cd labs/domain-7-security-and-safety/lab-4-keys-out-of-code
source ../../.venv/bin/activate        # Windows PowerShell: ..\..\.venv\Scripts\Activate.ps1
```

## Steps

1. Run the scanner with `python scan_secrets.py`.

```bash
python scan_secrets.py
```

What you should see: three LEAK lines (`NOTES.md`, `app.py`, `settings.json`) with the keys masked, a GAP for `.env` in `.gitignore`, and proof that your own key works, shown only as a character count.

2. Compare `sample_app/app.py` with `sample_app/app_fixed.py`. The fixed version passes no `api_key=`: the SDK finds `ANTHROPIC_API_KEY` in the environment.

3. Fix the app: copy `app_fixed.py` over `app.py`, delete the `anthropic_key` line from `settings.json`, and delete the key from `NOTES.md`.

4. Add a line `.env` to `sample_app/.gitignore`.

5. Run `python scan_secrets.py` again.

```bash
python scan_secrets.py
```

What you should see: `No keys in tracked files. PASS` and `PASS: .env is ignored`.

## Run it

```bash
python scan_secrets.py
```

## Change one thing

Scan the whole labs folder with `python scan_secrets.py ../..`. The scanner skips `.env` files on purpose, because that is where a key belongs, and finds only what git would commit. Then run `git check-ignore -v ../../.env` from the course folder to confirm git ignores your real key file.

## Check yourself

- A key is found in a committed file. What comes first? *Revoke and rotate it. The old commit still holds the key, and anyone who cloned the repository has a copy.*
- Why does `scan_secrets.py` print the key's length but never its value? *Output ends up in terminals, logs and screenshots. Prove a credential works without showing it.*

## Exam angle

An original exam-style question for this lab, written for this course from the exam guide. It is not a real exam item. Pick an answer before you read on.

A Kestrel developer finds an Anthropic API key in a committed settings file of the support app. The key works in both development and production. What should happen first?

- **A.** Delete the line in a new commit and push it straight away, so the current code on every branch no longer contains the key.
- **B.** Add a comment next to the key asking contributors not to copy, share or reuse it, and plan the rotation for the next release.
- **C.** Make the repository private straight away, so nobody outside the team can see the settings file or the key any more.
- **D.** Revoke and rotate the key now, then remove it from history, move secrets to a manager and split dev and prod keys.

**Answer: D.** The key may already be copied, so revoking it is the only step that stops misuse. Separate keys per environment limit the next leak.

Why A fails: The key stays in git history and still works. Why B fails: A comment is not a control, and the key still works until the rotation. Why C fails: Anyone who already cloned or forked it still has a working key.

More practice: the full timed practice exam (53 items, 120 minutes) at https://exams.tertiaryinfotech.com/practice-exams/anthropic/anthropic-ccdv-foundations
