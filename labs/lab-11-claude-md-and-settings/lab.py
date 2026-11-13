# /// script
# requires-python = ">=3.10"
# dependencies = ["anthropic>=2.0.0"]
# ///
"""Lab 11 · Skill 3.1 Claude Code Operation
Which CLAUDE.md files load, which settings win, and proof from a headless Claude Code run.

    uv run lab.py              # resolver, then two `claude -p` runs in a throwaway copy of workspace/
    uv run lab.py --offline    # resolver, then recorded `claude -p` output from samples/ (no Claude Code needed)
    uv run lab.py --touch src/refunds/refund.py   # what loads once Claude works on that file
"""
import fnmatch
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "kit"))
import ccdvf as K  # noqa: E402

HERE = Path(__file__).resolve().parent
WS = HERE / "workspace"        # the project: committed CLAUDE.md, rules, settings.json, plus personal *.local files
SIM = HERE / "simulated"       # stand-ins for ~/.claude and the managed policy, read only by the resolver
SAMPLES = HERE / "samples"     # trimmed real `claude -p --output-format json` results, for --offline


# ------------------------------------------------------------------ settings.json: one value wins, permission lists merge
def read_json(p):
    return json.loads(p.read_text()) if p.exists() else {}


def layers(cli):
    """Highest precedence first, as the Claude Code settings docs order them."""
    return [("managed", read_json(SIM / "managed" / "managed-settings.json")), ("command line", cli),
            ("project local", read_json(WS / ".claude" / "settings.local.json")),
            ("project shared", read_json(WS / ".claude" / "settings.json")), ("user", read_json(SIM / "user" / "settings.json"))]


def resolve(cli):
    ls = layers(cli)
    model = next(((name, l["model"]) for name, l in ls if "model" in l), ("default", None))       # first (highest) wins
    rules = {k: [(r, name) for name, l in ls for r in l.get("permissions", {}).get(k, [])] for k in ("deny", "ask", "allow")}
    return model, rules                                                                            # lists merged from all


def matches(rule, tool, arg):
    name, _, spec = rule.partition("(")
    if name != tool:
        return False
    if not spec:
        return True                                   # "Read" alone matches every Read
    spec = spec[:-1].removeprefix("./")
    return fnmatch.fnmatchcase(arg.removeprefix("./"), spec)


def decide(rules, tool, arg):
    """Deny is checked first, then ask, then allow. The first match decides, whichever file it came from."""
    for kind in ("deny", "ask", "allow"):
        for rule, level in rules[kind]:
            if matches(rule, tool, arg):
                return kind, f"{rule} ({level})"
    return "ask", "no rule matched: Claude Code prompts (and -p denies)"


# ------------------------------------------------------------------ CLAUDE.md: every file loads, nothing overrides
def rule_paths(p):
    """The `paths:` list in a rules file's frontmatter. No paths means the rule loads at launch."""
    lines, out, inside = p.read_text().splitlines(), [], False
    for ln in lines[1:lines[1:].index("---") + 1] if lines and lines[0] == "---" else []:
        inside = ln.startswith("paths:") or (inside and ln.startswith("  "))
        if inside and ln.strip().startswith("- "):
            out.append(ln.strip()[2:].strip('"'))
    return out


def instruction_files(touched=None):
    found = [("managed policy", SIM / "managed" / "CLAUDE.md", "launch"), ("user", SIM / "user" / "CLAUDE.md", "launch"),
             ("project", WS / "CLAUDE.md", "launch"), ("project local", WS / "CLAUDE.local.md", "launch")]
    for r in sorted((WS / ".claude" / "rules").glob("*.md")):
        globs = rule_paths(r)
        if not globs:
            found.append(("rule", r, "launch"))
        elif touched and any(fnmatch.fnmatchcase(touched, g) for g in globs):
            found.append(("path-scoped rule", r, f"on demand: {touched} matches {globs[0]}"))
    if touched:                                        # subfolder CLAUDE.md files load when Claude works there
        d = (WS / touched).parent
        while d != WS:
            if (d / "CLAUDE.md").exists():
                found.append(("subfolder", d / "CLAUDE.md", f"on demand: working in {d.relative_to(WS)}/"))
            d = d.parent
    return [f for f in found if f[1].exists()]


# ------------------------------------------------------------------ headless Claude Code
def claude_p(args, cwd, name, prompt, *extra):
    """One `claude -p` run with JSON output. Offline: the recorded result instead."""
    if args.offline:
        return json.loads((SAMPLES / f"{name}.json").read_text())
    cmd = ["claude", "-p", prompt, "--output-format", "json", "--model", args.model,
           "--setting-sources", "project,local",      # leave your own ~/.claude settings and hooks out of the experiment
           "--strict-mcp-config", "--no-session-persistence", *extra]
    p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=300)
    try:
        return json.loads(p.stdout)
    except ValueError:
        sys.exit(f"claude -p gave no JSON (exit {p.returncode}). Is Claude Code signed in? Try `claude auth login`.\n{p.stderr[-600:]}")


def main():
    args = K.parse(__doc__.splitlines()[1], lambda p: p.add_argument("--touch", default="src/refunds/refund.py"))
    K.title("Lab 11", "CLAUDE.md hierarchy and settings precedence", "offline: recorded claude -p output" if args.offline else f"live: claude -p, {args.model}")

    K.step("CLAUDE.md files at launch (all of them load, top down; none overrides another)")
    launch = instruction_files()
    for scope, path, when in launch:
        K.show(f"  {scope:<16}", f"{path.relative_to(HERE)}  [{when}]")
    K.step(f"after Claude touches {args.touch}")
    later = [f for f in instruction_files(args.touch) if f not in launch]
    for scope, path, when in later:
        K.show(f"  {scope:<16}", f"{path.relative_to(HERE)}  [{when}]")

    K.step("settings.json precedence: managed > command line > project local > project shared > user")
    (lvl, model), rules = resolve({})
    (cli_lvl, cli_model), _ = resolve({"model": args.model})
    K.show("  model, no flag", f"{model}  (from {lvl})")
    K.show("  model, --model", f"{cli_model}  (from {cli_lvl})")
    calls = [("Read", "./data/raw_export.csv"), ("Read", "./src/refunds/refund.py"), ("Bash", "curl https://pay.example.com"),
             ("Bash", "rm -rf build"), ("Bash", "git status"), ("Bash", "npm install")]
    verdicts = {}
    for tool, arg in calls:
        verdicts[(tool, arg)] = decide(rules, tool, arg)
        K.show(f"  {tool}({arg})", f"{verdicts[(tool, arg)][0].upper():<6} by {verdicts[(tool, arg)][1]}")

    K.step("ask headless Claude Code what it was told, in a throwaway copy of workspace/")
    tmp = tempfile.mkdtemp(prefix="ccdvf-lab11-")
    shutil.copytree(WS, tmp, dirs_exist_ok=True)
    if not args.offline and not shutil.which("claude"):
        sys.exit("Claude Code isn't installed. Install it, run `claude auth login`, or use --offline.")
    seen = claude_p(args, tmp, "rules_answer", "List every instruction you were given from CLAUDE.md or rules files, as short bullets, "
                    "and name the file each came from. Do not use tools.", "--tools", "", "--max-turns", "1")
    K.show("  result", seen["result"][:600])
    K.step("ask it to read a file the team's settings deny (the local file allows it, and so does --allowedTools)")
    denied = claude_p(args, tmp, "denied_read", "Read data/raw_export.csv and tell me how many data rows it has.",
                      "--tools", "Read", "--allowedTools", "Read", "--max-turns", "3")
    K.show("  permission_denials", ", ".join(f'{d["tool_name"]}({Path(d["tool_input"].get("file_path", "")).name})' for d in denied.get("permission_denials", [])) or "none")
    K.show("  result", denied["result"][:200])
    K.show("  cost of both runs (USD)", f"{seen.get('total_cost_usd', 0) + denied.get('total_cost_usd', 0):.5f}")
    shutil.rmtree(tmp, ignore_errors=True)

    K.step("evidence")
    text = seen["result"].lower()
    K.check(verdicts[("Read", "./data/raw_export.csv")][0] == "deny", "resolver: the team's deny beats the personal allow (deny is checked first)")
    K.check(lvl == "project local" and cli_lvl == "command line", "resolver: settings.local.json beats settings.json; --model beats both")
    K.check(any(s == "subfolder" for s, _, _ in later) and not any(s == "subfolder" for s, _, _ in launch), "the subfolder CLAUDE.md loads on demand, not at launch")
    K.check(not seen.get("is_error") and ("amount_cents" in text or "fakegateway" in text), "Claude Code saw a project rule from CLAUDE.md")
    K.check("refund-audit-7" not in text, "it did not see the subfolder CLAUDE.md at launch")
    K.check(any(d["tool_name"] == "Read" and "raw_export" in json.dumps(d["tool_input"]) for d in denied.get("permission_denials", [])),
            "Claude Code denied the Read, as the resolver predicted")
    K.finish("CLAUDE.md files add up and guarantee nothing; settings.json is enforced, one value wins by precedence, and a deny anywhere beats any allow.")


if __name__ == "__main__":
    main()
