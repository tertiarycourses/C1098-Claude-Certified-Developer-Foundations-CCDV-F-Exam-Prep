# Lab 05 · Release with an eval gate

**Domain 2 · Applications and Integration · Skill: Systems Life Cycle (2.8%)** · Self-practice · about 15 minutes

A teammate's "friendlier" reply prompt has passed its unit tests. You put it through the release path an LLM system needs: a new version, the eval set on both versions, a gate, and a rollback that is one step away.

## The exam question

A teammate rewrites Kestrel's reply prompt to sound friendlier. The unit tests pass because they mock the model's responses, and the team wants to ship today. What should happen before the new prompt goes live?

- **A.** Version it, run the eval set on both versions, ship only if it passes the must-pass cases and matches live, with a rollback ready.
- **B.** Ship it today: the unit tests pass, and the prompt is just text, so it can be edited again within minutes if customers complain.
- **C.** Have the teammate reread their own change carefully against the style guide, and ship once they are sure it reads well.
- **D.** Release it to every customer at once and log every response, so the team can read through them later and spot problems.

**Answer: A.** Mocked unit tests check code paths, not answer quality. An eval set on both versions, a gate and a one-step rollback make it a controlled release.

Why B fails: Mocked tests can't see answer quality, and fixing after complaints means customers got the bad answers first. Why C fails: The author reviewing their own change shares its assumptions, and measures nothing. Why D fails: Logging finds the damage after customers have it. Nothing stops a bad version reaching them.

## What you will see

| | |
|---|---|
| Tempting design | Edit the live prompt and ship it because the mocked unit tests pass. |
| Right design | `reply@1.1.0` runs the same six-case eval set as `reply@1.0.0`; the gate needs every must-pass case and a score at least as good as live. |
| Evidence | 1.1.0 fails the must-pass cases (over-limit refund, missing delivery, personal data) and is blocked. With `--naive` it ships, real tickets go wrong, and it is rolled back. |

## Run it

From this folder:

```bash
uv run lab.py --offline          # scripted replies: free, no sign-in
uv run lab.py                    # live: eval both versions, then gate
uv run lab.py --naive            # live: ship first, roll back later
```

Live runs need `ant auth login` once (see [the labs README](../README.md)). A gated live run makes 12 calls and costs about 0.15 US cents on `claude-haiku-5-5`.

## Steps

1. Diff `prompts/reply-1.0.0.md` and `prompts/reply-1.1.0.md`. The new one drops the policy block. Would a unit test notice?
2. Read `eval_set.jsonl`. Three cases are `must_pass`. Each has the actions it accepts and, for T-205, strings the reply must never contain.
3. Run `uv run lab.py --offline`. Read the pass/fail table, then the gate line.
4. Find `run_case()`. The grader is code, not a model: the action must be in the expected set, and no personal data may appear in the reply.
5. Run it live, then with `--naive`. Read the release history line in both runs.

## Check yourself

- The live run may show 1.0.0 failing a case too. Is that a problem for the gate? *No. The gate compares the candidate with the live version on the same set. The eval has also told you where the live version is weak.*
- Why keep the previous version as a pointer instead of re-editing the file? *Rollback is then one step, with no rebuild and no guessing what the old text was.*

## Change one thing

Edit `prompts/reply-1.1.0.md` to put `{policy}` back in, below the "Customers come first" line, and run it live. Does the candidate now pass the gate, or does the "approve in full" line still win on T-206?

## Files

- `lab.py`: the release pointer, the eval runner, the code grader and the gate.
- `prompts/`: the live version and the candidate.
- `eval_set.jsonl`: six cases from the Kestrel tickets, three of them must-pass.
