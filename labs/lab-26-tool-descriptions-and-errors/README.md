# Lab 26 · Fix the tool, not the prompt

**Domain 8 · Tools and MCPs · Skill: Tool Implementation (4.4%)** · In class · about 15 minutes

Two Kestrel tools with generic names. With vague descriptions, Claude picks the wrong one. With precise ones, it picks the right one. Then a refund ticket with a mistyped order id runs through a harness that returns errors as `is_error` tool results and holds the side-effecting `issue_refund` for a person's approval.

## The exam question

Kestrel's support agent has two tools, `kestrel_lookup` ("Look up records.") and `kestrel_search` ("Search data."). It often searches customers when asked about an order. When an order id is mistyped, the tool raises an exception and the agent loop crashes. Which change fixes both problems?

- **A.** Add a small router model that reads each request and picks `kestrel_lookup` or `kestrel_search` before Claude makes the call.
- **B.** Force `tool_choice` to the right tool on each request, and restart the agent loop automatically whenever an exception crashes it.
- **C.** Remove both tools and describe the customer and order data in the system prompt, so Claude answers without calling anything.
- **D.** Rewrite both descriptions to say what each covers and when not to use it, and return failures as `is_error` tool results.

**Answer: D.** Descriptions are the main thing Claude uses to choose a tool, and an error returned as an `is_error` tool result keeps the loop alive and tells Claude how to recover.

Why A fails: Adds a model and a failure point around a description problem, and does nothing about the crash. Why B fails: Needs the answer in advance, returns a 400 on Opus 5.5, Sonnet 5.5 and Fable 5.x, and a restart doesn't fix the crash. Why C fails: Removes live data access; the model can't look anything up.

## What you will see

| | |
|---|---|
| Tempting design | One-line descriptions; an exception (or a bare "error") when a lookup fails; a refund tool that runs as soon as Claude calls it. |
| Right design | Descriptions that say what each tool covers, its inputs, and when not to use it; `is_error` results with a next step; an approval gate before the side effect. |
| Evidence | Correct picks out of 4 for each description set; the bad id coming back as `is_error`; Claude recovering through the customer's order list; the refund waiting for approval. |

## Run it

From this folder:

```bash
uv run lab.py --offline        # scripted replies: free, no sign-in
uv run lab.py                  # live
uv run lab.py --approve yes    # the supervisor approves the refund
uv run lab.py --vague          # the refund run with vague descriptions and a bare "error"
uv run lab.py --web            # adds one server-tool call (web search, about 1 US cent extra)
```

A live run costs about 0.15 US cents on `claude-haiku-5-5`, plus about 1 cent if you add `--web`.

## Steps

1. Run `uv run lab.py --offline`. In step 1, the same four questions go to the same two functions. Only the descriptions change.
2. Open `lab.py` and compare `VAGUE` and `PRECISE`. The precise text says what each tool covers, what input it takes, and what it is not for.
3. Find `dispatch()`. Every `tool_use` gets exactly one `tool_result`. A `NotFound` becomes `is_error: true` with a next step; any other exception still returns a result, so the loop survives.
4. Find the `issue_refund` branch in `dispatch()`. The harness pauses and asks a supervisor (the `--approve` flag stands in for a person). A decline goes back to Claude as an `is_error` result that says what to tell the customer.
5. Run it live, then with `--vague`. With a bare "error", watch whether Claude still finds the right order. Nothing in that message tells it how.
6. Optional: `--web`. The web search tool is a **server tool**: Anthropic runs it inside the same API call, and your code never sends a `tool_result` for it. The block types show `server_tool_use` and `web_search_tool_result`.

## Check yourself

- Claude keeps choosing the customer tool for order questions. What's the first fix? *The descriptions. Say what each tool covers, its inputs, and when not to use it.*
- Where does approval for a side-effecting tool live with the client SDK? *In your harness, before you execute the call. In Claude Code it can be a PreToolUse hook or an `ask` permission rule; in Managed Agents an `always_ask` permission policy.*

## Change one thing

Edit `PRECISE["kestrel_search"]` and delete the sentence that starts "Use for shipping". Rerun live a few times and see whether the purchase question still lands on the right tool.

## Files

- `lab.py`: the tool definitions, the dispatch harness, the approval gate and the checks.
- `../kit/ccdvf.py` and `../kit/data/`: shared helpers and the Kestrel data.
