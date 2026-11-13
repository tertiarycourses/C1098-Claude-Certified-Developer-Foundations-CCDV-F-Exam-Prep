# /// script
# requires-python = ">=3.10"
# dependencies = ["anthropic>=2.0.0"]
# ///
"""Lab 10 · Skill 2.6 Configuration Management
Pin the model id and the prompt version in config, verify a content hash before every run, and log both with every call.

    uv run lab.py              # live, pinned config
    uv run lab.py --naive      # live, model from the environment and prompt read as-is: watch what drifts
    uv run lab.py --offline    # scripted replies, no network

The model comes from config.json, so --model is ignored here on purpose.
"""
import hashlib
import json
import os
import shutil
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "kit"))
import ccdvf as K  # noqa: E402

HERE = Path(__file__).parent
TICKET = {t["id"]: t for t in K.load_jsonl("tickets.jsonl")}["T-206"]
OVERRIDE = "claude-sonnet-5-5"


class PromptDrift(Exception):
    pass


def sha(text: str) -> str:
    return hashlib.sha256(text.replace("\r\n", "\n").encode()).hexdigest()   # normalise line endings so Windows checkouts hash the same


def load_pinned(config_file: Path, root: Path):
    """The right design: model and prompt come only from reviewed config, and the prompt must match its pinned hash."""
    cfg = json.loads(config_file.read_text())
    p = cfg["prompt"]
    text = (root / p["path"]).read_text()
    if sha(text) != p["sha256"]:
        raise PromptDrift(f"{p['path']} changed but config still pins {p['name']}@{p['version']} ({p['sha256'][:12]}). "
                          "Bump the version, run the evals, update config in a reviewed commit.")
    return cfg, text, sha(config_file.read_text())


def run(client, args, cfg, prompt, cfg_hash, log, naive=False):
    """One triage call. The right design logs what produced the output; the naive one logs only the output."""
    resp = K.call(client.messages.create, model=cfg["model"], max_tokens=cfg["max_tokens"], output_config={"effort": cfg["effort"]}, system=prompt,
                  messages=[{"role": "user", "content": f"<ticket>\n{TICKET['body']}\n</ticket>"}])
    out = K.text_of(resp).strip().splitlines()[0] if K.text_of(resp) else ""
    if naive:
        rec = {"ticket": TICKET["id"], "output": out}
    else:
        p = cfg["prompt"]
        rec = {"ts": time.strftime("%H:%M:%S"), "request_id": resp._request_id, "model_pinned": cfg["model"], "model_served": resp.model,
               "prompt": f"{p['name']}@{p['version']}", "prompt_sha256": p["sha256"][:12], "config_sha256": cfg_hash[:12],
               "stop_reason": resp.stop_reason, "tokens": [resp.usage.input_tokens, resp.usage.output_tokens], "ticket": TICKET["id"], "output": out}
    log.write(json.dumps(rec) + "\n"); log.flush()
    K.show("  logged", json.dumps(rec))
    return resp


def main():
    args = K.parse(__doc__.splitlines()[1], lambda p: p.add_argument("--naive", action="store_true"))
    K.title("Lab 10", "Pin models, version prompts", K.mode(args) + (", unpinned" if args.naive else ", pinned"))
    reply = lambda text: (lambda kw: K.msg(text, in_tok=110, out_tok=8))
    client = K.client(args, [reply("refund | normal"), reply("refund | high"), reply("refund | high")])
    work = Path(tempfile.mkdtemp(prefix="lab10-"))          # a throwaway copy: we edit a prompt here, never in your lab folder
    shutil.copytree(HERE / "prompts", work / "prompts")
    log_path = work / "calls.jsonl"
    log = log_path.open("w")
    calls, caught = [], None
    os.environ["KESTREL_MODEL"] = OVERRIDE                  # a teammate's shell, left over from an experiment

    K.step("1. Release triage@1.0.0 from config.json")
    if args.naive:
        model = os.environ.get("KESTREL_MODEL", "claude-haiku-5-5")      # the model comes from whoever's shell runs it
        cfg = {"model": model, "max_tokens": 1000, "effort": "low"}
        prompt = (work / "prompts/triage-1.0.0.md").read_text()
        K.show("  model", f"{model}  (from KESTREL_MODEL, not from any reviewed file)")
        calls.append(run(client, args, cfg, prompt, "", log, naive=True))
    else:
        try:
            cfg, prompt, h = load_pinned(HERE / "config.json", work)
        except PromptDrift as e:                            # your own edit to prompts/ trips the same check
            sys.exit(K.RED(f"BLOCKED before any call: {e}"))
        K.show("  model", f"{cfg['model']}  (pinned; KESTREL_MODEL={os.environ['KESTREL_MODEL']} is ignored)")
        calls.append(run(client, args, cfg, prompt, h, log))

    K.step("2. Someone edits prompts/triage-1.0.0.md in place: same file name, same version number")
    edited = work / "prompts/triage-1.0.0.md"
    edited.write_text(edited.read_text() + "Any refund above SGD 200 is high.\n")
    if args.naive:
        calls.append(run(client, args, cfg, edited.read_text(), "", log, naive=True))
    else:
        try:
            load_pinned(HERE / "config.json", work)
        except PromptDrift as e:
            caught = len(calls)
            print(K.RED(f"  BLOCKED before any call: {e}"))

    if not args.naive:
        K.step("3. The reviewed change: config.next.json pins triage@1.1.0 with its own hash")
        cfg2, prompt2, h2 = load_pinned(HERE / "config.next.json", work)
        calls.append(run(client, args, cfg2, prompt2, h2, log))
    else:
        K.step("3. Same code, another machine: KESTREL_MODEL unset")
        os.environ.pop("KESTREL_MODEL")
        calls.append(run(client, args, {"model": os.environ.get("KESTREL_MODEL", "claude-haiku-5-5"), "max_tokens": 1000, "effort": "low"}, edited.read_text(), "", log, naive=True))
    log.close()
    os.environ.pop("KESTREL_MODEL", None)

    K.step("evidence")
    recs = [json.loads(l) for l in log_path.read_text().splitlines()]
    spend = sum(K.cost(r.usage, r.model) for r in calls)   # the naive run may bill at Sonnet's price
    K.show("call log", str(log_path))
    K.show("models that answered", ", ".join(sorted({r.model for r in calls})))
    K.show("estimated spend (USD)", f"{spend:.5f}")
    if args.naive:
        print(K.YELLOW(f"\n{len(recs)} outputs from {len({r.model for r in calls})} models and 2 prompt texts, all labelled 'triage'. "
                       "The log can't say which model or prompt produced which answer, so nothing can be rolled back."))
        K.check(True, "the naive run finished: compare its log with the pinned run's")
    else:
        need = ("request_id", "model_pinned", "model_served", "prompt", "prompt_sha256", "config_sha256")
        K.check(all(all(r.get(k) for k in need) for r in recs), "every call logged request id, model, prompt version and content hashes")
        K.check(all(r["model_served"] == r["model_pinned"] for r in recs), "the model that answered is the pinned model, every time")
        K.check(all(r["model_served"] != OVERRIDE for r in recs), f"KESTREL_MODEL={OVERRIDE} in the environment did not change the model")
        K.check(caught == 1 and len(calls) == 2, "the in-place prompt edit was caught by its hash before any call")
        K.check(len({(r["prompt"], r["prompt_sha256"]) for r in recs}) == 2, "the log shows two releases: two versions, two hashes")
    K.finish("Pin the model id and the prompt version in reviewed config, and log both with every call, so any change is deliberate and reversible.")


if __name__ == "__main__":
    main()
