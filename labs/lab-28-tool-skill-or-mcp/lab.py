# /// script
# requires-python = ">=3.10"
# dependencies = ["anthropic>=2.0.0"]
# ///
"""Lab 28 · Skill 8.3 Agentic Customization
Built-in tool, custom tool, Skill or MCP server? Score your picks for six Kestrel needs, then watch a Skill load only when it's needed.

    uv run lab.py --picks TSBMTS     # score your six picks (B built-in, T custom tool, S Skill, M MCP server)
    uv run lab.py                    # the answer key, then the Skill demo (live)
    uv run lab.py --offline          # the same, with scripted replies
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "kit"))
import ccdvf as K  # noqa: E402

HERE = Path(__file__).resolve().parent
SKILLS = HERE / "skills"
TICKETS = {t["id"]: t for t in K.load_jsonl("tickets.jsonl")}
NAMES = {"B": "built-in tool", "T": "custom tool", "S": "Skill", "M": "MCP server"}

# (need, best letter, why it fits, why the tempting alternative doesn't)
CASES = [
    ("In Claude Code, read and edit files in the Kestrel support repo.", "B",
     "Read and Edit already ship with Claude Code. Nothing to build or maintain.", "A custom tool or server would rebuild what exists."),
    ("Agents must follow a 15-step house procedure for refund-denial replies: tone, which rule to cite, what data never to repeat.", "S",
     "It's know-how, not access. A Skill loads only when a denial reply is being written.", "A tool can't hold a long procedure well; a server is machinery for text."),
    ("One support app needs shipping quotes worked out from a rate table that app already holds.", "T",
     "One app, one new ability, data already local: a function in that app.", "An MCP server adds deployment for a capability nothing else uses."),
    ("Five teams' Claude apps need live stock levels from the inventory team's REST service, which that team maintains.", "M",
     "Reused across apps and maintained apart from any one of them: the case for a server.", "Five copies of a custom tool drift apart; a Skill can't add access."),
    ("An API app must check today's public courier advisories on the web.", "B",
     "Web search is a server tool: Anthropic runs it, you declare it.", "Writing your own search tool rebuilds a built-in."),
    ("Claude Code and three internal Claude apps must query the warehouse database, with access controlled in one place.", "M",
     "Several hosts, one connection point, credentials and access managed centrally.", "A Skill adds no connectivity; per-app tools spread the credentials around."),
]


def skill_meta(folder):
    _, fm, body = (folder / "SKILL.md").read_text().split("---", 2)
    meta = dict(ln.split(":", 1) for ln in fm.strip().splitlines())
    return {k.strip(): v.strip() for k, v in meta.items()}, body.strip()


def tokens(s):
    return max(1, len(s) // 4)


TOOLS = [{"name": "load_skill", "description": "Load the full instructions of one skill listed in the system prompt. Call it only when that skill's description matches the task.",
          "input_schema": {"type": "object", "properties": {"name": {"type": "string"}}, "required": ["name"], "additionalProperties": False}},
         {"name": "read_skill_file", "description": "Read a file that a loaded skill's instructions refer to, by its path inside the skill folder.",
          "input_schema": {"type": "object", "properties": {"name": {"type": "string"}, "path": {"type": "string"}}, "required": ["name", "path"], "additionalProperties": False}}]


def run_tool(b, loaded):
    """Level 2 and level 3 of progressive disclosure: the body, then a referenced file, only on request."""
    folder = SKILLS / b.input.get("name", "")
    if not (folder / "SKILL.md").exists():
        return f"No skill named {b.input.get('name')!r}.", True
    loaded.append((b.name, b.input.get("path", "SKILL.md")))
    if b.name == "load_skill":
        return skill_meta(folder)[1], False
    target = (folder / b.input["path"]).resolve()
    if folder.resolve() not in target.parents or not target.exists():      # stay inside the skill's folder
        return f"No file {b.input['path']!r} in this skill. Paths are relative to the skill folder.", True
    return target.read_text(), False


def fake(kw):
    task = kw["messages"][0]["content"]
    turn = sum(m["role"] == "assistant" for m in kw["messages"])
    if "T-204" in task and turn == 0:
        return K.msg([K.thinking(), K.tool_use("load_skill", {"name": "refund-denial-reply"})], "tool_use")
    if "T-204" in task and turn == 1:
        return K.msg([K.tool_use("read_skill_file", {"name": "refund-denial-reply", "path": "reference/reply-checklist.md"})], "tool_use")
    if "T-204" in task:
        return K.msg("Thank you for contacting us about your sleeping bag (K-5005). Refunds apply within 30 days of delivery (rule 1), and yours arrived 33 days ago. "
                     "We can replace it under rule 6. Reply 'replace' and we'll send a label within one business day.\nKestrel Outfitters Support")
    return K.msg("Yes, the merino base layer comes in navy, and it is machine washable on a cool wool cycle.")


def ask(client, args, system, task):
    msgs, loaded = [{"role": "user", "content": task}], []
    for _ in range(6):
        r = K.call(client.messages.create, model=args.model, max_tokens=3000, system=system, tools=TOOLS, messages=msgs)
        msgs.append({"role": "assistant", "content": r.content})
        if r.stop_reason != "tool_use":
            break
        res = []
        for b in K.tool_uses(r):
            out, err = run_tool(b, loaded)
            K.show(f"    {b.name}({json.dumps(b.input)})", f"{tokens(out)} tokens loaded")
            res.append({"type": "tool_result", "tool_use_id": b.id, "content": out, "is_error": err})
        msgs.append({"role": "user", "content": res})
    K.show("    reply", K.text_of(r)[:160].replace("\n", " "))
    return loaded


def main():
    args = K.parse(__doc__.splitlines()[1], lambda p: p.add_argument("--picks", default="", help="six letters from B, T, S, M, in case order"))
    K.title("Lab 28", "Tool, Skill or MCP?", K.mode(args))
    picks = args.picks.upper().strip()

    K.step("1. six Kestrel needs" + (f": your picks {picks}" if picks else ": the answer key (rerun with --picks to score yourself)"))
    score = 0
    for i, (need, best, why, why_not) in enumerate(CASES):
        mine = picks[i] if i < len(picks) else ""
        score += mine == best
        mark = "" if not mine else ("  right" if mine == best else f"  you: {NAMES.get(mine, mine)}")
        print(f"\n  {i + 1}. {need}\n     {K.BOLD(NAMES[best])}{mark}\n     why: {why}\n     not the other way: {why_not}")
    if picks:
        K.show("\n  your score", f"{score}/{len(CASES)}")

    K.step("2. a Skill in practice: only its name and description sit in context until a task needs it")
    folder = SKILLS / "refund-denial-reply"
    meta, body = skill_meta(folder)
    ref = folder / "reference" / "reply-checklist.md"
    sizes = (tokens(meta["name"] + meta["description"]), tokens(body), tokens(ref.read_text()))
    K.show("  tokens: metadata / body / reference", f"{sizes[0]} at startup / {sizes[1]} when used / {sizes[2]} if the body asks for it")
    system = ("You are a Kestrel Outfitters support assistant. Skills available (load one with load_skill only when its description "
              f"matches the task):\n- {meta['name']}: {meta['description']}")
    client = K.client(args, [fake] * 12)
    t = TICKETS["T-204"]
    K.step("task A: a refund we must turn down (T-204, delivered 33 days ago)")
    a = ask(client, args, system, f"Write the reply to ticket T-204. The order K-5005 was delivered 33 days ago, so no refund.\n<ticket>\n{t['body']}\n</ticket>")
    K.step("task B: a product question (T-207)")
    b = ask(client, args, system, f"Write the reply to ticket T-207.\n<ticket>\n{TICKETS['T-207']['body']}\n</ticket>")

    K.step("evidence")
    K.check(len(CASES) == 6 and all(c[1] in NAMES and c[2] and c[3] for c in CASES), "six needs, each with one best option and the reason")
    K.check(meta.get("name") == folder.name and "use when" in meta.get("description", "").lower(), "SKILL.md frontmatter: name matches the folder, description says when to use it")
    K.check(ref.exists() and "reference/reply-checklist.md" in body, "the body points to a reference file that exists")
    K.check(sizes[0] * 5 < sizes[1] + sizes[2], "at startup the Skill costs a small fraction of its full size")
    K.check(("load_skill", "SKILL.md") in a, "task A loaded the Skill when it was needed")
    K.check(not b, "task B never loaded it")
    K.finish("Built-in first; a Skill for know-how; a custom tool for one app's new ability; an MCP server when many apps share access maintained apart.")


if __name__ == "__main__":
    main()
