# Lab 2.3 · The API remembers nothing: send the history

**Domain 2 · Applications and Integration · Skill 2.3 Claude API Mechanics (6.8%)** · In class · about 10 minutes · Model: `claude-haiku-5-5`

A customer gives their order number, then asks for it again. You send the follow-up without the earlier turns, then with them, and see that the Messages API keeps no memory between calls.

## What you will learn

- The Messages API is stateless: every call must carry the whole conversation in `messages`.
- How to add a turn: append Claude's reply as an `assistant` message, then the next `user` message.
- Why long conversations cost more: you pay again for every earlier turn you resend.

## Files in this folder

| File | What it does |
|---|---|
| `conversation.py` | Asks a follow-up with and without the history, and prints the replies and the input tokens |
| `conversation.sh` | The same three-turn conversation as one curl request, so you can see the `messages` list |

## Before you start

Finish the one-time setup in [labs/README.md](../../README.md): `uv` installed, the `.venv` created with the requirements, and your key in `labs/.env`. Then open a terminal in this folder and activate the environment:

```bash
cd labs/domain-2-applications-and-integration/lab-3-conversation-state
source ../../.venv/bin/activate        # Windows PowerShell: ..\..\.venv\Scripts\Activate.ps1
```

On Windows, run the `.sh` scripts in Git Bash or WSL. The Python scripts run in any terminal.

## Steps

1. Run the Python version with `python conversation.py`.

```bash
python conversation.py
```

What you should see: without the history, Claude can't name the order. With the history, it answers K-5001, and the input tokens go up because all three turns were sent.

2. Open `conversation.py` and find `history.append({"role": "assistant", "content": r1.content})`. Claude's turn goes back exactly as it came, including any thinking block.

3. Look at the roles printed on the last line: `user`, `assistant`, `user`. Turns alternate, and the list always ends with a user turn.

4. Run the curl version with `bash conversation.sh`. Read the `messages` array in the script: the earlier turns are written out in full, because the server keeps nothing between calls.

```bash
bash conversation.sh
```

What you should see: the reply names K-5001, and the input tokens count all three turns.

## Run it

```bash
python conversation.py
bash conversation.sh
```

## Change one thing

In `conversation.sh`, delete the first two messages (the user turn and the assistant turn) so only the question is left, and run it again. Claude no longer knows the order. Nothing about your earlier calls was stored on the server.

## Check yourself

- A chatbot "forgets" what the user said two messages ago. Where is the bug? *In the client: it didn't send the earlier turns. The API only knows what is in `messages` on this call.*
- Why does each turn of a long chat cost more than the last? *Every call resends the whole history as input tokens. Prompt caching or trimming old turns brings that cost down.*

## Exam angle

An original exam-style question for this lab, written for this course from the exam guide. It is not a real exam item. Pick an answer before you read on.

Kestrel's chat feature calls the Messages API once per customer message and sends only the newest message. Customers complain that the assistant forgets what they said a minute earlier. What is the fix?

- **A.** Switch to a model with a larger context window, so the earlier messages in the chat stay available to it.
- **B.** Send the earlier user and assistant turns in messages on every call, trimming or caching as it grows.
- **C.** Tell Claude in the system prompt to remember each customer's earlier messages for the rest of the chat.
- **D.** Pass the same conversation id with every call, so the API can find and reload the customer's earlier turns.

**Answer: B.** The Messages API is stateless. Claude sees only what is in messages on this call, so the client must resend the conversation each time.

Why A fails: A bigger window holds more of what you send. The earlier turns were never sent. Why C fails: Claude can't remember across calls, whatever the prompt says. Nothing is stored between requests. Why D fails: The Messages API has no conversation id that reloads history. The client owns the conversation.

More practice: the full timed practice exam (53 items, 120 minutes) at https://exams.tertiaryinfotech.com/practice-exams/anthropic/anthropic-ccdv-foundations
