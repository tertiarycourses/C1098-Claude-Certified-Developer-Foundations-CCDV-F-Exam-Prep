# Lab 19 · Keep the case facts, drop the bulky records

**Domain 6 · Prompt and Context Engineering · Skill: Context Engineering (3.8%)** · In class · about 15 minutes

A support chat with eight order lookups. Each lookup returns a 40-field record. You measure what keeping every raw record costs, prune the records to the seven fields the agent uses, compact the older turns into a case-facts block, and prove the order ids, amounts and references all survived.

## The exam question

A Kestrel support chat runs for 40 turns. Each order lookup returns a 40-field record, and every record stays in history. Cost per turn keeps rising and late answers mix up orders. What change best fixes both problems?

- **A.** Switch to a model with a 1M-token context window, so all 40 records fit with room to spare and nothing ever has to be removed.
- **B.** Every ten turns, have Claude write a one-paragraph summary of the chat so far, replace the history with it, and drop the rest.
- **C.** Add a system prompt line telling Claude to ignore the record fields it doesn't need, and to double-check every order id before it answers.
- **D.** Trim each record to the needed fields as it enters history; compact old turns into a facts block with ids and amounts copied exactly.

**Answer: D.** Pruning removes the bulk at the source, and compaction shortens old history while code keeps the exact ids and amounts the later answers depend on.

Why A fails: Every turn still resends the noise, so cost keeps climbing and quality still drops. Why B fails: A free-text summary can drop or round the very ids and amounts that matter later. Why C fails: The fields are still in context and still billed; a prompt can't remove tokens.

## What you will see

| | |
|---|---|
| Tempting design | Every raw 40-field tool record stays in history, so each turn resends all of them. |
| Right design | Records are pruned to seven fields as they enter history. Older turns become a `<case_facts>` block built by code, plus a short summary written by Claude. The last turns stay as they were. |
| Evidence | Input tokens per turn for raw and pruned history, the size of the final request both ways, and the final answer (order, amount, reference) still correct from the compacted context. |

## Run it

From this folder:

```bash
uv run lab.py --offline          # scripted replies: free, no sign-in
uv run lab.py                    # live: token counts, one compaction call, two answers
uv run lab.py --keep 1           # compact everything except the last turn
```

Live runs need `ant auth login` once (see [the labs README](../README.md)). Token counting is free. A live run costs about 0.2 US cents on `claude-haiku-5-5`.

## Steps

1. Run `uv run lab.py --offline`. Look at the first step: one raw order record has 40 fields, and the pruned one has 7.
2. Read the turn-by-turn table. Both columns grow, because history always grows. The raw column grows three to four times faster.
3. Find `prune()` and `case_facts()` in `lab.py`. Pruning happens in your own tool wrapper. The case-facts block is built by code from the tool data and the transcript, so ids, amounts and references are copied, never retyped by a model.
4. Run it live: `uv run lab.py`. Compare the input tokens of the two final requests, and check that the compacted context still gives order K-5005, SGD 420 and reference ESC-3302. Sometimes the raw history gives a worse answer, because the noise in the records pulls the model off course. That is drift.
5. Run `uv run lab.py --keep 1`. More is compacted, the request gets smaller, and the facts check still passes because the facts never depended on the summary.

## Check yourself

- Why build the case-facts block in code instead of asking Claude to include the amounts in its summary? *A summary can round an amount or drop a reference, and you would only find out later. Code copies them exactly.*
- The API also offers tool result clearing (beta `clear_tool_uses_20250919`) and server-side compaction (beta `compact_20260112`). When is pruning in your own code the better first step? *When you control the tool. Pruning stops the bulk from ever entering history, costs nothing, and doesn't disturb the prompt cache later.*

## Change one thing

Add `"tracking_no"` to `NEEDED` and rerun. The pruned column grows a little. Every field you keep is resent on every later turn, so keep only what the task uses.

## Files

- `lab.py`: the recorded conversation, the 40-field record builder, pruning, the case-facts block, token counting and the final question.
- `../kit/ccdvf.py`: shared helpers (sign-in, offline replies, cost, checks).
- `../kit/data/`: the Kestrel Outfitters customers, orders, tickets and policy every lab uses.
