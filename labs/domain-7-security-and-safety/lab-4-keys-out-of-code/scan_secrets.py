"""Lab 7.4 · Find the leaked key, then keep keys out.

Scans a folder (default: sample_app/) for Anthropic keys in files, checks that .gitignore keeps .env out
of git, then proves YOUR key works from the environment without ever printing it.
Run from this folder with the labs environment active:
    python scan_secrets.py               # scan sample_app/
    python scan_secrets.py some/folder   # scan another folder
"""
import os
import re
import sys
from pathlib import Path

import anthropic
from dotenv import load_dotenv

MODEL = "claude-haiku-5-5"       # every lab uses Claude Haiku 5.5
KEY = re.compile(r"sk-ant-[A-Za-z0-9_-]{8,}")
PLACEHOLDERS = {"sk-ant-your-key-here"}
SKIP_DIRS = {".git", ".venv", "__pycache__", "node_modules", "out"}

root = Path(sys.argv[1] if len(sys.argv) > 1 else "sample_app")
print(f"1. Scanning {root}/ for Anthropic keys")
leaks = 0
for path in sorted(root.rglob("*")):
    if not path.is_file() or SKIP_DIRS & set(path.parts) or path.name == ".env":
        continue          # a .env file is SUPPOSED to hold the key: what matters is that git ignores it (step 2)
    for n, line in enumerate(path.read_text(errors="ignore").splitlines(), 1):
        for m in KEY.finditer(line):
            if m.group(0) in PLACEHOLDERS:
                continue
            leaks += 1
            print(f"   LEAK  {path}:{n}  {m.group(0)[:14]}…  (masked)")
print(f"   {leaks} key(s) found in files that git would commit." if leaks else "   No keys in tracked files. PASS")

print(f"\n2. Does {root}/.gitignore keep .env out of git?")
gi = root / ".gitignore"
rules = [l.strip() for l in gi.read_text().splitlines()] if gi.exists() else []
print("   PASS: .env is ignored" if any(r in (".env", ".env*", "*.env", "/.env") for r in rules)
      else "   GAP: add a line '.env' to .gitignore before anyone creates a .env file")

print("\n3. Your own key: loaded from labs/.env into the environment, never printed")
load_dotenv()
if not os.environ.get("ANTHROPIC_API_KEY"):
    raise SystemExit("   ANTHROPIC_API_KEY is not set. Copy labs/.env.example to labs/.env and paste your key.")
print(f"   ANTHROPIC_API_KEY is set ({len(os.environ['ANTHROPIC_API_KEY'])} characters, value not shown)")
client = anthropic.Anthropic()   # no api_key= argument: the SDK reads the environment
n = client.messages.count_tokens(model=MODEL, messages=[{"role": "user", "content": "ping"}]).input_tokens
print(f"   The key works: count_tokens returned {n} tokens (count_tokens is free)")

print("\nFix order for a real leak: 1) revoke and rotate the key in the Console, 2) move it to .env or a secrets manager,")
print("3) git-ignore .env, 4) remove it from history, 5) use separate keys (and workspaces) for dev and prod.")
