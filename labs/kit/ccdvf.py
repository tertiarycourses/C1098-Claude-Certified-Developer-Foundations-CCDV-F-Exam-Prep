"""ccdvf.py: shared helpers for the CCDV-F labs (Kestrel Outfitters support desk).

Every lab is one file, lab.py, that imports this kit:

    uv run lab.py              # live: calls Claude through your sign-in
    uv run lab.py --offline    # scripted replies: no network, no cost, same code path

Live runs use the Anthropic Python SDK with no API key in code. The SDK finds your
credentials in this order: ANTHROPIC_API_KEY, ANTHROPIC_AUTH_TOKEN, then the OAuth
profile written by `ant auth login`. Model: claude-haiku-5-5 unless you pass --model
or set CCDVF_MODEL.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path
from types import SimpleNamespace as NS

KIT = Path(__file__).resolve().parent
DATA = KIT / "data"
DEFAULT_MODEL = os.environ.get("CCDVF_MODEL", "claude-haiku-5-5")

# USD per million tokens (input, output). First-party Claude API list prices, checked 3 Nov 2026.
# Cache reads cost about 0.1x input (0.05x on Opus 5.5 and Sonnet 5.5); 5-minute cache writes 1.25x.
PRICES = {
    "claude-haiku-5-5": (0.10, 0.50),
    "claude-sonnet-5-5": (2.00, 10.00),
    "claude-opus-5-5": (4.00, 20.00),
    "claude-fable-5-2": (8.00, 40.00),
}
CACHE_READ = {"claude-opus-5-5": 0.05, "claude-sonnet-5-5": 0.05, "claude-fable-5-2": 0.025}

USE_COLOUR = sys.stdout.isatty() and not os.environ.get("NO_COLOR")
def _c(code, t): return f"\033[{code}m{t}\033[0m" if USE_COLOUR else t
GREEN, RED, BOLD, DIM, CYAN, YELLOW = (lambda t: _c("32", t)), (lambda t: _c("31", t)), (lambda t: _c("1", t)), (lambda t: _c("2", t)), (lambda t: _c("36", t)), (lambda t: _c("33", t))


# ------------------------------------------------------------------ arguments and client
def parse(description: str, extra=None) -> argparse.Namespace:
    """Standard flags for every lab. `extra(parser)` may add the lab's own flags."""
    p = argparse.ArgumentParser(description=description)
    p.add_argument("--offline", action="store_true", help="use scripted replies: no network, no cost")
    p.add_argument("--model", default=DEFAULT_MODEL, help=f"model id (default {DEFAULT_MODEL})")
    if extra:
        extra(p)
    a = p.parse_args()
    if not a.offline and os.environ.get("ANTHROPIC_API_KEY"):
        print(DIM("Note: ANTHROPIC_API_KEY is set, so it is used instead of your `ant auth login` sign-in."))
    return a


def client(args, script=None, **fake_kw):
    """Live: anthropic.Anthropic(). Offline: a FakeClient that replays `script`.

    script: a list whose items are Message objects (see msg()) or callables taking the
    request kwargs and returning one. Each messages.create() call takes the next item."""
    if args.offline:
        return FakeClient(script or [], **fake_kw)
    try:
        import anthropic
    except ImportError:
        sys.exit("The anthropic package is missing. Run the lab with `uv run lab.py`, which installs it.")
    return anthropic.Anthropic()


def call(fn, *a, **kw):
    """Run one live API call with readable errors instead of a stack trace."""
    try:
        return fn(*a, **kw)
    except TypeError as e:
        if "authentication" in str(e).lower():
            sys.exit("Not signed in to the Claude API. Run `ant auth login`, or run this lab with --offline.")
        raise
    except Exception as e:  # anthropic errors, imported lazily so --offline needs no package
        name = type(e).__name__
        if name == "AuthenticationError":
            sys.exit("Sign-in rejected or expired. Run `ant auth login`, or use --offline.")
        if name in ("RateLimitError", "OverloadedError", "InternalServerError", "APIConnectionError", "APITimeoutError"):
            sys.exit(f"{name}: the API is busy or unreachable. Wait a minute and rerun, or use --offline.\n{e}")
        raise


# ------------------------------------------------------------------ fake responses (offline mode)
_ids = {"n": 0}
def _id(prefix):
    _ids["n"] += 1
    return f"{prefix}_offline_{_ids['n']:03d}"


def text(t: str):
    return NS(type="text", text=t, citations=None)


def thinking(t: str = ""):
    """Current models think adaptively by default; the block's text is empty unless display is set."""
    return NS(type="thinking", thinking=t, signature="offline")


def tool_use(name: str, input: dict, id: str | None = None):
    return NS(type="tool_use", id=id or _id("toolu"), name=name, input=input)


def msg(blocks, stop_reason="end_turn", in_tok=120, out_tok=60, cache_read=0, cache_write=0, model=None):
    """A Message-like object with the fields the labs read."""
    if isinstance(blocks, str):
        blocks = [text(blocks)]
    usage = NS(input_tokens=in_tok, output_tokens=out_tok, cache_read_input_tokens=cache_read,
               cache_creation_input_tokens=cache_write)
    return NS(id=_id("msg"), type="message", role="assistant", model=model or "offline-script",
              content=list(blocks), stop_reason=stop_reason, stop_sequence=None, stop_details=None, usage=usage,
              _request_id="req_offline")


class _FakeStream:
    def __init__(self, m):
        self._m = m
        self.text_stream = self._words()

    def _words(self):
        for b in self._m.content:
            if b.type == "text":
                for w in b.text.split(" "):
                    time.sleep(0.01)
                    yield w + " "

    def __enter__(self): return self
    def __exit__(self, *a): return False
    def get_final_message(self): return self._m


class _FakeMessages:
    def __init__(self, owner): self.o = owner

    def create(self, **kw):
        self.o.calls.append(kw)
        if not self.o.script:
            raise RuntimeError("offline script ran out of replies: the lab made more calls than it scripted")
        nxt = self.o.script.pop(0)
        r = nxt(kw) if callable(nxt) else nxt
        if isinstance(r, Exception):
            raise r
        r.model = kw.get("model", r.model)
        return r

    def stream(self, **kw):
        return _FakeStream(self.create(**kw))

    def count_tokens(self, **kw):
        blob = json.dumps({k: kw.get(k) for k in ("system", "messages", "tools")}, default=str)
        return NS(input_tokens=max(1, len(blob) // 4))


class FakeClient:
    """Stands in for anthropic.Anthropic() when --offline is set."""
    def __init__(self, script, **kw):
        self.script = list(script)
        self.calls = []
        self.messages = _FakeMessages(self)
        for k, v in kw.items():
            setattr(self, k, v)

    def with_options(self, **kw):
        """Mirrors anthropic.Anthropic.with_options (timeout, max_retries): a no-op offline."""
        return self


# ------------------------------------------------------------------ reading responses
def text_of(m) -> str:
    """Join every text block. Never read content[0]: a thinking block can come first."""
    return "".join(b.text for b in m.content if getattr(b, "type", "") == "text").strip()


def tool_uses(m):
    return [b for b in m.content if getattr(b, "type", "") == "tool_use"]


def cost(usage, model: str) -> float:
    pin, pout = PRICES.get(model, PRICES["claude-haiku-5-5"])
    cr = getattr(usage, "cache_read_input_tokens", 0) or 0
    cw = getattr(usage, "cache_creation_input_tokens", 0) or 0
    return (usage.input_tokens * pin + cw * pin * 1.25 + cr * pin * CACHE_READ.get(model, 0.1) + usage.output_tokens * pout) / 1e6


# ------------------------------------------------------------------ data
def load_json(name: str):
    return json.loads((DATA / name).read_text())


def load_jsonl(name: str):
    return [json.loads(l) for l in (DATA / name).read_text().splitlines() if l.strip()]


# ------------------------------------------------------------------ printing and checks
_checks = []


def title(lab: str, name: str, mode: str = ""):
    print(BOLD(f"\n=== {lab}: {name} ===") + (DIM(f"  [{mode}]") if mode else ""))


def mode(args) -> str:
    return "offline: scripted replies" if args.offline else f"live: {args.model}"


def step(t: str):
    print(CYAN(f"\n-- {t}"))


def show(label: str, value):
    v = value if isinstance(value, str) else json.dumps(value, indent=2, default=str)
    print(f"{DIM(label + ':')} {v}")


def check(cond: bool, label: str) -> bool:
    _checks.append((bool(cond), label))
    print((GREEN("  PASS ") if cond else RED("  FAIL ")) + label)
    return bool(cond)


def finish(lesson: str = "") -> None:
    """Print the check summary and the lesson; exit 1 if any check failed."""
    ok = sum(c for c, _ in _checks); n = len(_checks)
    print(BOLD(f"\nChecks: {ok}/{n} passed"))
    if lesson:
        print(YELLOW("Exam takeaway: ") + lesson)
    sys.exit(0 if ok == n else 1)
