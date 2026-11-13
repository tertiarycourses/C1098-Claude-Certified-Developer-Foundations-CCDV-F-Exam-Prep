# Lab 28 · Built-in tool, custom tool, Skill or MCP server?

**Domain 8 · Tools and MCPs · Skill: Agentic Customization (4.1%)** · Self-practice · about 15 minutes

Six Kestrel needs. You pick the extension for each; the lab scores you and explains every answer. Then a small Skill folder shows progressive disclosure: only its name and description sit in context until a task needs the rest.

## The exam question

Kestrel has a 15-step procedure for writing refund-denial replies: the tone, which policy rule to cite, and which personal data never to repeat. It needs no new system access, and agents use it a few times a day. What should the team build?

- **A.** A Skill: a SKILL.md whose description says when to use it, with the checklist in a referenced file.
- **B.** A local MCP server that returns the full 15-step procedure as a tool result whenever an agent asks for it.
- **C.** A custom tool named `write_denial_reply` that takes the ticket and returns a reply that follows the procedure.
- **D.** Paste the full 15-step procedure into every agent's system prompt, so the rules are always in front of the model.

**Answer: A.** The gap is know-how, not access. A Skill costs a few dozen tokens until it's needed, then loads its body and any referenced file.

Why B fails: A server to deliver text: deployment with no new access gained. Why C fails: Squeezes a long procedure into a tool. Why D fails: Pays for the whole procedure on every request, including those that never deny a refund.

## What you will see

| | |
|---|---|
| Tempting design | Reach for the most machinery: an MCP server for everything, or the whole procedure in every prompt. |
| Right design | Built-in first; a Skill for know-how; a custom tool for one app's new ability; an MCP server when several apps share access maintained apart. |
| Evidence | Your score out of 6 with the reasons, then the Skill loading for a refund denial (body, then checklist) and staying unloaded for a product question. |

## Run it

From this folder:

```bash
uv run lab.py --offline --picks MMMMMM   # score the "MCP for everything" answer, scripted replies
uv run lab.py --picks BBBBBB             # replace with your six letters: B built-in, T custom tool, S Skill, M MCP server
uv run lab.py                            # the answer key, then the live Skill demo
```

A live run costs about 0.1 US cents on `claude-haiku-5-5`.

## Steps

1. Read the six needs in `CASES` at the top of `lab.py` (or run without `--picks` to see them with answers). Cover the answers and write your six letters first.
2. Run `uv run lab.py --picks` followed by your six letters (for example `--picks TSBMTS`) and read the reason for each miss.
3. Open `skills/refund-denial-reply/SKILL.md`. The frontmatter is level 1 (always in context). The body is level 2 (loaded when used). `reference/reply-checklist.md` is level 3 (read only if the body asks for it).
4. In `lab.py`, the system prompt lists only the skill's name and description. `load_skill` and `read_skill_file` play the part Claude Code's Skill tool plays: they bring in more only on request.
5. Run it live. Task A (a denial) should load the body and then the checklist. Task B (a product question) should load nothing.

## Check yourself

- A capability is used by one small app and may never be reused. MCP server or custom tool? *A custom tool. A server adds deployment and maintenance with no benefit until something else needs it.*
- Can a Skill give Claude access to your internal REST API? *Not by itself. A Skill adds instructions and scripts, not credentials or connectivity. Pair it with a custom tool or an MCP server.*

## Change one thing

Change the skill's `description` to "Refund procedures." and rerun live. A vague description is a vague trigger: see whether task A still loads it.

## Files

- `lab.py`: the six needs and their answers, the scoring, and the progressive-disclosure demo.
- `skills/refund-denial-reply/`: a small Skill (SKILL.md plus a reference file).
- `../kit/ccdvf.py` and `../kit/data/`: shared helpers and the Kestrel data.
