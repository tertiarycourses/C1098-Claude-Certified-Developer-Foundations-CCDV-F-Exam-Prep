# Lab 25 · Find the leaked keys, then keep them out

**Domain 7 · Security and Safety · Skill: Identity, Secrets, and Key Management (1.6%)** · Self-practice · about 15 minutes

The lab builds a small support-bot repository in your temporary folder with keys in five wrong places and two configuration mistakes. You scan it, fix it, scan it again, see which credential the SDK would use on your own machine without printing any of them, and make one call that is logged by request id, never by key.

All key values are obviously fake (for example `sk-ant-api03-FAKE-EXAMPLE-0000`) and are assembled when the lab runs, so no key-shaped string is stored in this folder.

## The exam question

A Kestrel developer finds an Anthropic API key in a committed settings file of the support app. The key works in both development and production. What should happen first?

- **A.** Delete the line in a new commit and push it straight away, so the current code on every branch no longer contains the key.
- **B.** Revoke and rotate the key now, then remove it from history, move secrets to a manager and split dev and prod keys.
- **C.** Make the repository private straight away, so nobody outside the team can see the settings file or the key any more.
- **D.** Add a comment next to the key asking contributors not to copy, share or reuse it, and plan the rotation for the next release.

**Answer: B.** The key may already be copied, so revoking it is the only step that stops misuse. Separate keys per environment limit the next leak.

Why A fails: The key stays in git history and still works. Why C fails: Anyone who already cloned or forked it still has a working key. Why D fails: A comment is not a control, and the key still works until the rotation.

## What you will see

| | |
|---|---|
| Tempting design | The key is deleted in a new commit, still works, and is shared by dev and prod. |
| Right design | Keys revoked and rotated first (in the Console), then removed from code, CLAUDE.md and app config; `.env` git-ignored; `Read(./.env)` denied to Claude Code; `${ORDERS_TOKEN}` in `.mcp.json`; separate dev and prod workspaces and key variables. |
| Evidence | Every finding with file and line (values masked), zero findings after the fix, which credential source the SDK uses on your machine, and an access log line with a request id and no secret. |

## Run it

From this folder:

```bash
uv run lab.py --offline          # scripted reply for the one API call: free, no sign-in
uv run lab.py                    # live: one tiny call (a fraction of a US cent)
uv run lab.py --keep             # keep the fixture repo (before and after) so you can open it
```

Live runs need `ant auth login` once (see [the labs README](../README.md)).

## Steps

1. Run `uv run lab.py --offline` and read step 1. Keys sit in `app.py`, `CLAUDE.md`, `config/settings.yaml` (an admin key, which never belongs in an app), `.mcp.json` (a literal bearer token) and `.env`, which isn't git-ignored. Claude Code could also read `.env`, and dev and prod share one workspace and key.
2. Read `fix()` in `lab.py`. Its docstring starts with the step code can't do for you: revoke and rotate every exposed key in the Console. Removing a key from the files doesn't remove it from git history.
3. Read step 3. The SDK looks for `ANTHROPIC_API_KEY`, then `ANTHROPIC_AUTH_TOKEN`, then the `ant auth login` profile. The lab reports only whether each is set and how long it is. It never opens the profile's credential file.
4. Run it live: `uv run lab.py`. The access log line records the time, request id, model and credential *source*. That's what you need to monitor and audit access, and it's safe to keep.
5. Run `uv run lab.py --keep` and open `before-fix/` and `kestrel-support-bot/` side by side.

## Check yourself

- Why is a key in an ignored `.env` acceptable on a developer machine, but not in `CLAUDE.md`? *`.env` stays local and out of git. `CLAUDE.md` is committed and loaded into Claude's context, where a prompt injection could make it leak.*
- Production needs a credential with no long-lived key to leak. What fits? *Workload Identity Federation: short-lived tokens from your identity provider. Or a service account key kept in the platform's secret store.*

## Change one thing

Export a variable in your shell before a run: `export ANTHROPIC_AUTH_TOKEN=not-a-real-token`, then `uv run lab.py --offline`. Step 3 now says the SDK will use `ANTHROPIC_AUTH_TOKEN`, ahead of your sign-in, and still shows only its length. Run `unset ANTHROPIC_AUTH_TOKEN` afterwards. A forgotten exported variable silently overrides the sign-in for everything in that shell.

## Files

- `lab.py`: the fixture builder, the scanner, the fix, credential resolution and the logged call.
- `../kit/ccdvf.py`: shared helpers (sign-in, offline replies, cost, checks).
