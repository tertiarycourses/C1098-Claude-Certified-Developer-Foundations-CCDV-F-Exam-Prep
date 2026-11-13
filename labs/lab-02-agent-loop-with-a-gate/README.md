# Lab 02 · Agent loop with a gate in code

**Domain 1 · Agents and Workflows · Skill: Agent Construction with Claude (5.3%)** · In class · about 15 minutes

You write the loop every Claude agent runs on, and you put one business rule where the model can't talk its way past it.

## The exam question

A support agent built with the Claude API can refund orders. The system prompt says "Never refund more than SGD 200 without a supervisor." In testing, about 1 in 40 refund conversations still ends with a refund above SGD 200. What is the most reliable fix?

- **A.** Check every `issue_refund` call in code before it runs, and deny ones above SGD 200 with a reason the model can act on.
- **B.** Repeat the limit in capital letters at the end of the system prompt, where the latest instructions get the most attention.
- **C.** Add three few-shot examples of the agent refusing refunds above SGD 200 and escalating, so the model learns the behaviour.
- **D.** Cap the loop at five turns, so a conversation ends before the agent has enough turns to reach a large refund.

**Answer: A.** A check in code runs on every call, whatever the model decided, so the failure rate drops to zero. The denial reason comes back as an error `tool_result`, and Claude escalates.

Why B fails: It makes the rule more likely to be followed, never certain. Why C fails: Examples are guidance, not enforcement, so the rule is still only likely to hold. Why D fails: Cuts off healthy runs and does nothing about a refund made on turn three.

## What you will see

| | |
|---|---|
| Tempting design | The limit lives only in the system prompt, so it works most of the time. |
| Right design | A gate runs before `issue_refund`, denies amounts above SGD 200, and returns the reason as an error `tool_result`. |
| Evidence | The gate denies the SGD 649 refund, Claude escalates to a supervisor, and the loop ends on `stop_reason = end_turn`. |

## Run it

From this folder:

```bash
uv run lab.py --offline          # scripted replies: free, no sign-in
uv run lab.py                    # live, gate on (ticket T-206: SGD 649 tent)
uv run lab.py --no-gate          # live, the policy only in the prompt
uv run lab.py --ticket T-201     # an SGD 189 refund the agent may make
```

Live runs need `ant auth login` once (see [the labs README](../README.md)). A live run costs about 0.1 US cents on `claude-haiku-5-5`.

## Steps

1. Run `uv run lab.py --offline` and read each turn. Every turn prints the `stop_reason` that decided what the loop did next.
2. Find the loop in `lab.py`. It appends the assistant turn, runs every `tool_use` block, then sends **all** the results back in **one** user message.
3. Find `gate()`. It runs before every tool call. It checks identity, then the SGD 200 limit, and returns a reason when it denies.
4. Run it live: `uv run lab.py`. Claude may ask for the refund, be denied, and escalate, or it may escalate straight away. Either way, no refund above SGD 200 runs.
5. Run `uv run lab.py --no-gate`. Now only the prompt stands between Claude and the refund. Whatever happens, notice that nothing in the code guarantees it.

## Check yourself

- Why does the loop stop on `stop_reason` and not on `MAX_TURNS`? *Because `end_turn` means the work is done. A turn cap cuts off long healthy runs and lets short broken ones spin. Keep the cap as a runaway guard.*
- Why does a denied call come back as a `tool_result` with `is_error: true` instead of being dropped? *Every `tool_use` needs a matching `tool_result`. The error text tells Claude what to do next, here to escalate.*

## Change one thing

Lower `LIMIT` to `150` and run `--ticket T-201` (SGD 189). The same gate now escalates a refund it used to allow, and you didn't edit the prompt at all.

## Files

- `lab.py`: the loop, the four tools, and the gate.
- `../kit/ccdvf.py`: shared helpers (sign-in, offline replies, cost, checks).
- `../kit/data/`: the Kestrel Outfitters customers, orders, tickets and policy every lab uses.
