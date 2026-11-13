# /// script
# requires-python = ">=3.10"
# dependencies = ["anthropic>=2.0.0"]
# ///
"""Lab 12 · Skill 3.1 Claude Code Operation
A project skill and a subagent definition, run headless: JSON and stream-json output, then resume the session.

    uv run lab.py              # three `claude -p` runs in a throwaway copy of workspace/
    uv run lab.py --offline    # the same parsing on recorded output in samples/ (no Claude Code needed)
"""
import collections
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "kit"))
import ccdvf as K  # noqa: E402

HERE = Path(__file__).resolve().parent
WS = HERE / "workspace"
SKILL = WS / ".claude" / "skills" / "refund-check"
AGENT = WS / ".claude" / "agents" / "policy-checker.md"
SAMPLES = HERE / "samples"
RESULT_FIELDS = ("result", "session_id", "total_cost_usd", "num_turns", "is_error")


def frontmatter(p):
    """Split a SKILL.md or agent file into its YAML frontmatter (simple key: value lines) and its body."""
    _, fm, body = p.read_text().split("---", 2)
    return {k.strip(): v.strip() for k, v in (ln.split(":", 1) for ln in fm.strip().splitlines() if ":" in ln)}, body.strip()


def tokens(s):
    return max(1, len(s) // 4)    # rough: about 4 characters a token


def claude_p(args, cwd, name, prompt, *extra, stream=False):
    """Run `claude -p` and parse its output. Offline: read the recorded output instead; the parsing is the same."""
    if args.offline:
        raw = (SAMPLES / name).read_text()
    else:
        fmt = ["--output-format", "stream-json", "--verbose"] if stream else ["--output-format", "json"]
        cmd = ["claude", "-p", prompt, *fmt, "--model", args.model,
               "--setting-sources", "project,local",   # keep your own ~/.claude settings and hooks out of the run
               "--strict-mcp-config", *extra]
        p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=300)
        raw = p.stdout
        if not raw.strip():
            sys.exit(f"claude -p printed nothing (exit {p.returncode}). Is Claude Code signed in? Try `claude auth login`.\n{p.stderr[-600:]}")
    if stream:
        return [json.loads(line) for line in raw.splitlines() if line.strip()]   # one JSON event per line
    return json.loads(raw)                                                      # one result object


def main():
    args = K.parse(__doc__.splitlines()[1])
    K.title("Lab 12", "Skills, subagents and headless mode", "offline: recorded claude -p output" if args.offline else f"live: claude -p, {args.model}")

    K.step("the skill: only its name and description load at startup; the body and references load when it runs")
    fm, body = frontmatter(SKILL / "SKILL.md")
    refs = [p for p in SKILL.rglob("*") if p.is_file() and p.name != "SKILL.md"]
    K.show("  name / description", f"{fm.get('name')} / {fm.get('description', '')[:90]}...")
    K.show("  tokens at startup", tokens(fm.get("name", "") + fm.get("description", "")))
    K.show("  tokens when used", f"{tokens(body)} (body) + {sum(tokens(p.read_text()) for p in refs)} (reference files, read only if needed)")
    afm, abody = frontmatter(AGENT)
    K.step("the subagent definition: its own prompt, tools and model, and its own context window when it runs")
    K.show("  name / tools / model", f"{afm.get('name')} / {afm.get('tools')} / {afm.get('model')}")

    if not args.offline and not shutil.which("claude"):
        sys.exit("Claude Code isn't installed. Install it, run `claude auth login`, or use --offline.")
    tmp = tempfile.mkdtemp(prefix="ccdvf-lab12-")
    shutil.copytree(WS, tmp, dirs_exist_ok=True)

    K.step("1. run the skill headless: claude -p '/refund-check K-5003' --output-format json")
    first = claude_p(args, tmp, "skill_run.json", "/refund-check K-5003", "--tools", "Read,Skill", "--allowedTools", "Read,Skill", "--max-turns", "6")
    for f in RESULT_FIELDS:
        K.show(f"  {f}", first.get(f))

    K.step("2. resume that session by id and ask about it")
    again = claude_p(args, tmp, "resume_run.json", "Which order id did you just check? Reply with the id only.",
                     "--resume", first["session_id"], "--tools", "", "--max-turns", "1")
    K.show("  session_id", again["session_id"])
    K.show("  result", again["result"])

    K.step("3. the same kind of run as a stream: one JSON event per line, as it happens")
    events = claude_p(args, tmp, "stream.jsonl", "Reply with the single word: ready", "--tools", "", "--max-turns", "1", "--no-session-persistence", stream=True)
    kinds = collections.Counter(f"{e['type']}/{e.get('subtype') or '-'}" for e in events)
    K.show("  events", ", ".join(f"{k} x{n}" for k, n in kinds.items()))
    init = next((e for e in events if e.get("subtype") == "init"), {})
    K.show("  init: project skill and agent found", f"{'refund-check' in init.get('skills', [])} / {'policy-checker' in init.get('agents', [])}")
    shutil.rmtree(tmp, ignore_errors=True)
    spend = sum(r.get("total_cost_usd", 0) for r in (first, again, events[-1]))
    K.show("  cost of the three runs (USD)", f"{spend:.5f}")

    K.step("evidence")
    K.check(fm.get("name") == SKILL.name and "use when" in fm.get("description", "").lower(), "the skill's name matches its folder and its description says when to use it")
    K.check(afm.get("tools") == "Read", "the subagent is limited to the Read tool (least privilege)")
    K.check(all(f in first for f in RESULT_FIELDS) and not first["is_error"] and "K-5003" in first["result"], "the JSON result has result, session_id, total_cost_usd, num_turns")
    K.check(again["session_id"] == first["session_id"] and "K-5003" in again["result"], "--resume continued the same session, with its history")
    K.check(bool(init) and events[-1]["type"] == "result", "stream-json opened with an init event and closed with a result event")
    K.check("refund-check" in init.get("skills", []) and "policy-checker" in init.get("agents", []), "Claude Code discovered the project skill and the subagent")
    K.finish("Headless mode is claude -p: --output-format json for one result to parse, stream-json for events as they happen, --resume <session_id> to continue.")


if __name__ == "__main__":
    main()
