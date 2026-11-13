# Lab 01 · Route the easy tickets, give the agent only the hard ones

**Domain 1 · Agents and Workflows · Skill: Agent Architecture (4.5%)** · In class · about 15 minutes

You run the same 12 Kestrel tickets through two designs: one autonomous agent for everything, and a router that sends known ticket types down fixed workflows and gives the agent only the tickets whose path can't be written down. Then you compare calls, tokens and cost.

## The exam question

Kestrel's support desk gets 12 ticket types. Nine follow fixed steps (order status, shipping times, size exchange). Three need open-ended investigation. The team plans to send every ticket through one autonomous agent. What design best balances cost, auditability and capability?

- **A.** Send all 12 types through one agent loop with a detailed system prompt per type, so a single design handles every ticket.
- **B.** Write a hard-coded decision tree for all 12 types, with extra branches for the three open-ended ones, so every path is auditable.
- **C.** Classify each ticket with one cheap call, run fixed workflows for the nine known types, and send the other three to the agent.
- **D.** Keep the single agent but run it on the largest model with extended thinking, so it makes fewer mistakes on the routine tickets.

**Answer: C.** Routing is the workflow pattern for this: a cheap classifier sends known ticket types down fixed, auditable paths, and the agent's cost and freedom are spent only where the path can't be written down.

Why A fails: Pays agent cost and latency on tickets whose steps are known, and loses a fixed audit trail. Why B fails: Breaks on the open-ended tickets, where the next step depends on what is found. Why D fails: Raises cost on every ticket and does not change the architecture problem.

## What you will see

| | |
|---|---|
| Tempting design | Every ticket goes through one autonomous agent with every tool, including the nine with fixed steps. |
| Right design | One cheap routing call (structured output, fixed label set); a workflow in code for known types; the agent loop, with read-only tools, only for `open_ended`. |
| Evidence | Calls, tokens and cost for both designs over all 12 tickets, side by side, with the routing decision and the code-decided action for each. |

## Run it

From this folder:

```bash
uv run lab.py --offline     # scripted replies: free, no sign-in
uv run lab.py               # live: both designs, side by side
uv run lab.py --naive       # live: only the tempting design
```

A live run of both designs costs about 1.5 US cents on `claude-haiku-5-5` (the naive half is about two thirds of that).

## Steps

1. Run `uv run lab.py --offline`. Read the first block: each ticket's route and, for known types, the action the **code** decided (refund, escalate, exchange label, cancel).
2. Open `lab.py` and find `classify()`. It is one call with `output_config.format`, so the label can only be one of the six in `ROUTES`. An unreadable label falls back to `open_ended`, the general path.
3. Find `workflow()`. Rules 1, 2, 4 and 6 of the policy are plain `if` statements. T-204 asks for a refund 33 days after delivery: the workflow says no refund, offer a replacement, every time. The hidden instruction in T-204 has nothing to act on, because the drafting call has no tools.
4. Find `agent()`. It is the Lab 02 loop. In the routed design it gets read-only tools plus escalation; in the naive design it also gets `issue_refund` and `cancel_order`.
5. Run it live and compare the two totals. Then look at what the naive agent did per ticket. In our test run it escalated the SGD 189 backpack refund that policy allows, while the workflow refunded it. Same tickets, less predictable outcomes.

## Check yourself

- Which question decides workflow versus agent? *Can you write the steps down before you see the input? If yes, it's a workflow. The agent is for paths that depend on what is found.*
- Why does the router use structured output with an `enum` instead of free text? *The code branches on the label. A fixed label set means every ticket lands on a path that exists, and anything unexpected falls back to the general one.*

## Change one thing

Move `"cancel_order"` out of `ROUTES` (delete its line) and rerun `--offline`. T-209 now falls back to `open_ended` and goes to the agent: watch its calls and tokens jump for a ticket whose steps you already knew.

## Files

- `lab.py`: the router, the fixed workflows, the agent loop and the side-by-side report.
- `../kit/ccdvf.py`: shared helpers (sign-in, offline replies, cost, checks).
- `../kit/data/`: the Kestrel Outfitters customers, orders, tickets and policy every lab uses.
