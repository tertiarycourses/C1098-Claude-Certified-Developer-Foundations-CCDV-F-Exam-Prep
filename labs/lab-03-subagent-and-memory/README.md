# Lab 03 · Keep the noisy history out of the main thread

**Domain 1 · Agents and Workflows · Skill: Agent Patterns and Frameworks (4.9%)** · Self-practice · about 15 minutes

Two patterns from the skill statement, in one run: a subagent reads a customer's raw history in its own context window and returns a short structured summary, and a memory file carries that summary into the next session so nothing is read twice.

## The exam question

A support agent must answer "Has this customer had problems before?" by reading every past ticket and order for the customer. The raw history fills the agent's context and later answers in the same session get worse. Which change fixes the cause?

- **A.** Move to a model with a 1M-token context window, so the full history fits beside the conversation and nothing is dropped.
- **B.** Put the full history in the system prompt with `cache_control`, so later turns read it from cache at a tenth of the price.
- **C.** Add a system prompt rule telling the agent to ignore history older than 90 days and focus on tickets relevant to the question.
- **D.** Let a subagent read the raw history in its own context and return a short structured summary, saved to a memory file for later sessions.

**Answer: D.** Context isolation keeps the raw reading out of the main thread, and a memory file carries the result into later sessions instead of re-reading everything.

Why A fails: Delays the problem; a bigger window filled with noise still degrades answers and costs more. Why B fails: Caching reduces cost, not the noise the model has to read. Why C fails: The noise is still in context; a prompt can't remove it.

## What you will see

| | |
|---|---|
| Tempting design | The main thread calls `get_raw_history` itself, and every later turn in the session carries the raw threads, auto-replies and e-mail footers. |
| Right design | The main thread calls `ask_history_subagent`. The subagent reads the raw history in its own call and returns a JSON summary (structured output). The summary is saved to `memories/C-1004.md`. |
| Evidence | Main-thread input tokens with and without isolation, the subagent's own tokens, and a second session that loads the memory file and makes no subagent call. |

## Run it

From this folder:

```bash
uv run lab.py --offline            # scripted replies: free, no sign-in
uv run lab.py                      # live: both designs, then session 2
uv run lab.py --customer C-1001    # a customer with a shorter history
```

A live run costs about 0.3 US cents on `claude-haiku-5-5`. The `memories/` folder is created by the lab and is git-ignored.

## Steps

1. Run `uv run lab.py --offline` and read the evidence table. Note the three numbers: main thread without isolation, main thread with a subagent, and the subagent's own window.
2. Open `history.jsonl`. This is what a real ticket system returns: long threads, auto-acknowledgements, scan logs and e-mail disclaimers. Only a few lines matter.
3. In `lab.py`, find `subagent()`. It is a separate `messages.create` call with its own `messages` list. The raw history goes in there and never into the main conversation. `output_config.format` makes it return the fields the main thread needs.
4. Find `save_memory()` and the session 2 block. The harness loads `memories/C-1004.md` into the new session's system prompt at start, the way Claude Code loads CLAUDE.md and auto memory. No tool is offered, so nothing is re-read.
5. Run it live. The answers in both designs may look equally good on this small history. The point is the token column: the tempting design pays for the raw history on every later turn, and it grows with every ticket the customer files.

## Check yourself

- The subagent still reads all the raw history. Where did the saving come from? *The main thread stops carrying it. The subagent pays once, in a window that is thrown away; every later main-thread turn carries only the summary.*
- What does the memory file give you that a bigger context window doesn't? *Persistence across sessions. Each new session starts empty; the file is reloaded at start instead of the history being re-read.*

## Change one thing

Run `uv run lab.py --customer C-1001`. The history is short, so the gap between the two designs is small. Subagents earn their cost when the side reading is large or noisy, not by default.

## Files

- `lab.py`: both main-thread designs, the subagent, the memory file and session 2.
- `history.jsonl`: raw past tickets, order events and notes for C-1004 and C-1001 (fictional).
- `.gitignore`: keeps `memories/` out of git.
- `../kit/ccdvf.py` and `../kit/data/`: shared helpers and the Kestrel data.
