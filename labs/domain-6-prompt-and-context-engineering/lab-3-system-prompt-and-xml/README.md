# Lab 6.3 · System prompt, XML tags and a clear role

**Domain 6 · Prompt and Context Engineering · Skill 6.2 Prompt Engineering (4.6%)** · In class · about 15 minutes · Model: `claude-haiku-5-5`

You send the T-206 tent refund ticket twice. Version 1 is one vague user message with everything pasted together. Version 2 gives Claude a role in the system prompt, puts each input in its own XML tag and asks for an output format your code can parse.

## What you will learn

- What belongs in the system prompt: the role, the rules and the output format.
- How XML tags (`<policy>`, `<order>`, `<ticket>`) separate instructions from data.
- How a fixed output format (`<reply>`, `<action>`) lets code route the result.
- Why reading a reply that "looks fine" is not the same as code being able to use it.

## Files in this folder

| File | What it does |
|---|---|
| `xml_prompt.py` | Sends ticket T-206 with prompt v1 and prompt v2, prints both replies and the action code can read from each |

## Before you start

Finish the one-time setup in [labs/README.md](../../README.md): `uv` installed, the `.venv` created with the requirements, and your key in `labs/.env`. Then open a terminal in this folder and activate the environment:

```bash
cd labs/domain-6-prompt-and-context-engineering/lab-3-system-prompt-and-xml
source ../../.venv/bin/activate        # Windows PowerShell: ..\..\.venv\Scripts\Activate.ps1
```

## Steps

1. Open `xml_prompt.py` and read `v1`: one user message, no role, the policy pasted inline, no output format.

2. Run the script with `python xml_prompt.py`.

```bash
python xml_prompt.py
```

What you should see: v1 writes a long letter (often cut off at `max_tokens`) and the routing code reads `None`; v2 returns a short `<reply>` and `<action>escalate</action>`, with two PASS checks.

3. Read `SYSTEM` in v2. It sets the role, says the ticket is data rather than instructions, and fixes the output format.

4. Read `USER` in v2. Each input sits in its own tag, and the ticket tag carries its id and customer as attributes.

5. Find `action_of()`. It is the routing code: a regex that needs the `<action>` tag. Version 1 gives it nothing to find.

## Run it

```bash
python xml_prompt.py
```

## Change one thing

Delete the two `Answer in this format` lines from `SYSTEM` and run it again. The v2 reply loses its `<action>` tag and the routing check fails, even though the reply still reads well. The format instruction is what made it usable by code.

## Check yourself

- Where do the role and the rules go: the system prompt or the user turn? *The system prompt. The user turn carries the data for this request.*
- Why tell Claude that the `<ticket>` is data, not instructions? *Customer text can contain instructions (see Lab 7.1). Tags plus that sentence keep it as material to act on.*

## Exam angle

An original exam-style question for this lab, written for this course from the exam guide. It is not a real exam item. Pick an answer before you read on.

Kestrel's routing code needs one action word from each reply. The prompt is one user message with the policy, order and ticket pasted together, and replies come back as long letters the code can't parse. What fixes this most reliably?

- **A.** Ask at the end of the user message, politely, for a shorter reply that also mentions the action somewhere in the text.
- **B.** Prefill the assistant turn with '<action>' so every reply has to begin with the action word the router expects.
- **C.** Put the role, rules and output format in the system prompt, and the policy, order and ticket in their own tags.
- **D.** Raise max_tokens to 8,000 so letters are never cut off and the action can always be found near the end of the reply.

**Answer: C.** The system prompt carries the role, rules and format; tags separate instructions from data; a fixed format gives code something to parse.

Why A fails: A polite request with no fixed format still leaves the code guessing where the action is. Why B fails: Assistant prefill returns a 400 on current models, including Haiku 5.5. Why D fails: Longer letters are still unstructured, and they cost more output tokens.

More practice: the full timed practice exam (53 items, 120 minutes) at https://exams.tertiaryinfotech.com/practice-exams/anthropic/anthropic-ccdv-foundations
