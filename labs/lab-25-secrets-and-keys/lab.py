# /// script
# requires-python = ">=3.10"
# dependencies = ["anthropic>=2.0.0"]
# ///
"""Lab 25 · Skill 7.4 Identity, Secrets, and Key Management
Scan a fixture repo for leaked keys, fix it, check environments, and resolve credentials without printing any.

    uv run lab.py              # scan, fix, rescan, show credential resolution, one tiny live call
    uv run lab.py --offline    # the same, with a scripted reply instead of the live call
    uv run lab.py --keep       # keep the generated fixture repo so you can open it
"""
import fnmatch
import json
import os
import re
import shutil
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "kit"))
import ccdvf as K  # noqa: E402

# Every value below is an obviously FAKE example, assembled at run time so no key-shaped string sits in this file.
P = "sk-ant-"
FAKE = {n: f"{P}{kind}-FAKE-EXAMPLE-000{n}" for n, kind in ((0, "api03"), (1, "api03"), (2, "admin01"), (4, "api03"))}
FAKE_MCP = "kst_live_FAKE_EXAMPLE_0003"

PATTERNS = [
    (re.compile(r"sk-ant-(?:api|admin|oat|ort)\d\d-[A-Za-z0-9_\-]{4,}"), "Anthropic key or token"),
    (re.compile(r"(?i)\bbearer\s+(?!\$\{)[A-Za-z0-9_\-.]{12,}"), "literal bearer token"),
]


def fixture(root):
    """A small support-bot repo with secrets in five wrong places and two configuration mistakes."""
    files = {
        "app.py": f'import anthropic\nclient = anthropic.Anthropic(api_key="{FAKE[0]}")\n',
        "support_bot.py": "import anthropic\nclient = anthropic.Anthropic()  # reads ANTHROPIC_API_KEY or the ant profile\n",
        ".env": f"ANTHROPIC_API_KEY={FAKE[1]}\n",
        "config/settings.yaml": f"model: claude-haiku-5-5\nadmin_key: {FAKE[2]}\n",
        ".mcp.json": json.dumps({"mcpServers": {"orders": {"type": "http", "url": "https://orders.kestrel.example/mcp",
                                                           "headers": {"Authorization": f"Bearer {FAKE_MCP}"}}}}, indent=1),
        "CLAUDE.md": f"# Support bot\nUse the staging key {FAKE[4]} when testing.\n",
        ".gitignore": "__pycache__/\n*.pyc\n",
        ".claude/settings.json": json.dumps({"permissions": {"allow": ["Bash(pytest *)"]}}, indent=1),
        "environments.json": json.dumps({"dev": {"workspace": "kestrel-dev", "key_env": "ANTHROPIC_API_KEY_DEV", "spend_limit_usd": 50},
                                         "prod": {"workspace": "kestrel-dev", "key_env": "ANTHROPIC_API_KEY_DEV", "spend_limit_usd": 2000}}, indent=1),
    }
    for rel, text in files.items():
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        (root / rel).write_text(text)


def ignored(root, rel):
    pats = [l.strip() for l in (root / ".gitignore").read_text().splitlines() if l.strip() and not l.startswith("#")]
    return any(fnmatch.fnmatch(rel, p.rstrip("/")) or fnmatch.fnmatch(Path(rel).name, p.rstrip("/")) or rel.startswith(p) for p in pats)


def mask(v):
    return f"{v[:10]}... ({len(v)} chars)"     # enough to find it, never enough to use it


def scan(root):
    """Return findings as (file, line, what). Keys in an ignored .env are allowed: that is where local secrets live."""
    out = []
    for f in sorted(p for p in root.rglob("*") if p.is_file()):
        rel = f.relative_to(root).as_posix()
        if ignored(root, rel):
            continue
        for n, line in enumerate(f.read_text().splitlines(), 1):
            for rx, what in PATTERNS:
                for m in rx.finditer(line):
                    out.append((rel, n, f"{what}: {mask(m.group(0).split()[-1])}"))
    if not ignored(root, ".env"):
        out.append((".gitignore", 0, ".env is not git-ignored"))
    deny = json.loads((root / ".claude/settings.json").read_text()).get("permissions", {}).get("deny", [])
    if "Read(./.env)" not in deny:
        out.append((".claude/settings.json", 0, "Claude Code may read .env (no Read(./.env) deny rule)"))
    env = json.loads((root / "environments.json").read_text())
    if env["dev"]["workspace"] == env["prod"]["workspace"] or env["dev"]["key_env"] == env["prod"]["key_env"]:
        out.append(("environments.json", 0, "dev and prod share a workspace or key: a dev leak reaches production"))
    return out


def fix(root):
    """The remediation, after the keys have been revoked and rotated (step one, always, done in the Console)."""
    (root / "app.py").write_text("import anthropic\nclient = anthropic.Anthropic()  # credential from the environment\n")
    (root / "config/settings.yaml").write_text("model: claude-haiku-5-5\n")               # the admin key never ships with the app
    m = json.loads((root / ".mcp.json").read_text())
    m["mcpServers"]["orders"]["headers"]["Authorization"] = "Bearer ${ORDERS_TOKEN}"     # expanded from the environment
    (root / ".mcp.json").write_text(json.dumps(m, indent=1))
    (root / "CLAUDE.md").write_text("# Support bot\nKeys come from the environment. Never paste one here.\n")
    (root / ".gitignore").write_text("__pycache__/\n*.pyc\n.env\n")
    s = json.loads((root / ".claude/settings.json").read_text())
    s["permissions"]["deny"] = ["Read(./.env)", "Read(./.env.*)"]
    (root / ".claude/settings.json").write_text(json.dumps(s, indent=1))
    e = json.loads((root / "environments.json").read_text())
    e["prod"].update(workspace="kestrel-prod", key_env="ANTHROPIC_API_KEY_PROD")
    (root / "environments.json").write_text(json.dumps(e, indent=1))


def credential_sources():
    """The SDK's order: ANTHROPIC_API_KEY, then ANTHROPIC_AUTH_TOKEN, then the `ant auth login` profile. Values are never read out."""
    cfg = Path(os.environ.get("ANTHROPIC_CONFIG_DIR") or Path.home() / ".config" / "anthropic")
    prof = os.environ.get("ANTHROPIC_PROFILE", "default")
    rows = [("ANTHROPIC_API_KEY", f"set ({len(os.environ['ANTHROPIC_API_KEY'])} chars)" if os.environ.get("ANTHROPIC_API_KEY") else "not set"),
            ("ANTHROPIC_AUTH_TOKEN", f"set ({len(os.environ['ANTHROPIC_AUTH_TOKEN'])} chars)" if os.environ.get("ANTHROPIC_AUTH_TOKEN") else "not set"),
            (f"ant profile '{prof}'", "present (file not opened)" if (cfg / "credentials" / f"{prof}.json").exists() else "not found")]
    used = next((n for n, v in rows if not v.startswith("not")), "none")
    return rows, used


def main():
    args = K.parse(__doc__.splitlines()[1], lambda p: p.add_argument("--keep", action="store_true", help="keep the fixture repo"))
    K.title("Lab 25", "Secrets and keys", K.mode(args))
    root = Path(tempfile.mkdtemp(prefix="lab25-")) / "kestrel-support-bot"
    fixture(root)
    printed = []
    say = lambda label, v: (printed.append(str(v)), K.show(label, v))

    K.step("1. scan the repo as it was committed")
    before = scan(root)
    for rel, n, what in before:
        printed.append(what)
        print(f"  {rel}{':' + str(n) if n else ''}  {what}")
    if args.keep:
        shutil.copytree(root, root.parent / "before-fix")    # so you can open both versions

    K.step("2. fix: revoke and rotate first, then remove, ignore, deny and separate")
    fix(root)
    after = scan(root)
    say("findings after the fix", len(after) or "none")
    for rel, n, what in after:
        print(f"  {rel}{':' + str(n) if n else ''}  {what}")

    K.step("3. which credential the SDK will use on this machine (no values printed)")
    rows, used = credential_sources()
    for name, state in rows:
        say(f"  {name:<24}", state)
    say("SDK will use", used)

    K.step("4. one call, logged by request id and credential source, never by key")
    client = K.client(args, [K.msg([K.thinking(), K.text("OK")], in_tok=14, out_tok=3)])
    r = K.call(client.messages.create, model=args.model, max_tokens=500, output_config={"effort": "low"},
               messages=[{"role": "user", "content": "Reply with the single word OK."}])
    line = json.dumps({"ts": datetime.now(timezone.utc).isoformat(timespec="seconds"), "request_id": getattr(r, "_request_id", None),
                       "model": r.model, "credential_source": "offline" if args.offline else used, "input_tokens": r.usage.input_tokens})
    say("access log line", line)

    K.step("evidence")
    say("estimated spend (USD)", f"{K.cost(r.usage, args.model):.6f}")
    files = {f for f, _, _ in before}
    K.check({"app.py", "CLAUDE.md", "config/settings.yaml", ".mcp.json"} <= files, "the scan found keys in code, CLAUDE.md, app config and .mcp.json")
    K.check(any(".env is not git-ignored" in w for *_, w in before) and any("share a workspace" in w for *_, w in before), "it found the .gitignore gap and the shared dev/prod key")
    K.check(not after, "after the fix the repo has no findings")
    K.check(K.text_of(r).strip().upper().startswith("OK"), f"the call worked with the resolved credential ({'scripted' if args.offline else used})")
    secrets = [v for k, v in os.environ.items() if k in ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN") and v] + list(FAKE.values()) + [FAKE_MCP]
    K.check(not any(s in p for s in secrets for p in printed + [line]), "no full secret value was printed or logged")
    if args.keep:
        say("fixture repo kept at", f"{root.parent} (before-fix/ and the fixed kestrel-support-bot/)")
    else:
        shutil.rmtree(root.parent, ignore_errors=True)
    K.finish("Keep keys out of code, prompts and agents: environment or secret store, .env ignored, separate dev and prod keys, and rotate first on any leak.")


if __name__ == "__main__":
    main()
