# Lab 14 · Trace to origin

**Domain 4 · Eval, Testing, and Debugging · Skill: Debugging and Error Handling (2.6%)** · Self-study · about 15 minutes

Seven recorded runs of the Kestrel support desk, six of them failing. For each one you decide where the failure began: in your integration code, or in the model's output. Then you see the small eval that would have caught it.

## The exam question

Kestrel's support agent sometimes emails a customer a blank reply. The trace for one such run shows HTTP 200, `stop_reason: end_turn`, and a response whose `content` holds a `thinking` block followed by a `text` block with a complete, polite answer. What is the most likely cause?

- **A.** The model declined silently and sent empty text; raising the effort level would make it commit to a reply.
- **B.** `max_tokens` is too low, so thinking used up the budget and the reply text was cut off before it started.
- **C.** The system prompt never tells the model to always reply to the customer, so it sometimes chooses not to.
- **D.** The code reads `content[0].text`, and in these runs a thinking block came before the text block.

**Answer: D.** The trace shows the model wrote a full answer, so the fault is in how the code read it. Thinking blocks can come first: join the text blocks instead of reading `content[0]`.

Why A fails: A decline shows `stop_reason` `refusal`, not `end_turn`. Why B fails: A cut-off shows `stop_reason` `max_tokens`, not `end_turn`, and the trace holds a complete answer. Why C fails: Edits the prompt for a model that already answered.

## What you will see

| | |
|---|---|
| Tempting design | Every bad result is treated as "the model got it wrong", so the team edits the prompt. |
| Right design | First check what the model received and what the code read back. Only when both are right is it a model-output problem. |
| Evidence | Four integration faults (dropped `tool_result`, `content[0]` read, regex JSON parse, batch results mapped by position), two model faults (wrong field, invented order id), one healthy control, and a live replay of the invented-id run graded by the same eval. |

## Run it

From this folder:

```bash
uv run lab.py --offline          # scripted replies: free, no sign-in
uv run lab.py                    # analyse the traces, then replay R-06 live 3 + 3 times
uv run lab.py --runs 5           # more replays: a rate needs more than one run
```

Live runs need `ant auth login` once (see [the labs README](../README.md)). A live run costs about 0.08 US cents on `claude-haiku-5-5`.

## Steps

1. Open `traces.jsonl`. Each line is one run: the ticket, the symptom the team reported, each request and response, and what the app did with the response (`app`).
2. Run `uv run lab.py --offline`. For each run, read the layer, the check that fired and its evidence.
3. Open `lab.py` and read `origin()`. It runs the integration checks first. If the model never received the right data, or the code misread what came back, the model is not the suspect.
4. Read the harness table. Integration checks become contract tests on recorded responses. Model checks (`well_formed`, `grounded`) become eval assertions over a ticket set.
5. Run it live. R-06 is replayed as recorded and with the fix (a `list_orders` tool and a rule against guessing ids). The recorded failure may not reproduce on every run: that's non-determinism, and the reason you measure a rate.

## Check yourself

- A request fails with 400: "tool_use ids were found without tool_result blocks immediately after". Should you change the prompt? *No. It is an integration bug: every `tool_use` needs a `tool_result` with its id in the next user message.*
- The model called `lookup_order` with an id the customer never gave. Integration or model? *Model output: the request held the right data and the code read the call correctly. Fix it with a tool to look the id up, a clear rule, and an eval case that checks grounding.*

## Change one thing

In `traces.jsonl`, change R-07's `parsed_input.order_id` to `"K-5002"` and rerun offline. The healthy control is now flagged as an integration fault by `input parsed`, and the first two checks fail: one wrong field in the app's record moves the blame.

## Files

- `lab.py`: the integration and model checks, `origin()`, and the live replay.
- `traces.jsonl`: seven recorded runs (R-01 to R-07) with symptoms and expected origins.
- `../kit/ccdvf.py`: shared helpers (sign-in, offline replies, cost, checks).
