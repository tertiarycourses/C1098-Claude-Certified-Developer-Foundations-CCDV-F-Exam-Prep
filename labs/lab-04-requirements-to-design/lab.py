# /// script
# requires-python = ">=3.10"
# dependencies = ["anthropic>=2.0.0"]
# ///
"""Lab 04 · Skill 2.1 Understanding Requirements
Split a business brief into functional and infrastructure requirements, then let each one decide a design choice.

    uv run lab.py              # live: Claude extracts the requirements, code decides the design
    uv run lab.py --offline    # scripted extraction, no network
    uv run lab.py --naive      # also score the tempting design: one big model, realtime, on Bedrock
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "kit"))
import ccdvf as K  # noqa: E402

BRIEF = (Path(__file__).parent / "requirements.md").read_text()
KINDS = ["capability", "latency", "volume", "budget", "data_location", "billing", "quality"]
# Design assumptions you would measure on real traffic: tokens in/out per request.
DRAFT, TAG = (2500, 400), (800, 20)
# What each platform offers (Claude docs platform pages, Nov 2026). Check the live pages before you commit.
PLATFORMS = {"Claude API": dict(batches=True, us_only=True, aws_bill=False),
             "Claude Platform on AWS": dict(batches=True, us_only=True, aws_bill=True),
             "Amazon Bedrock": dict(batches=False, us_only=False, aws_bill=True)}
TIERS = ["claude-opus-5-5", "claude-sonnet-5-5", "claude-haiku-5-5"]   # strongest first

SCHEMA = {"type": "object", "additionalProperties": False, "required": ["requirements"], "properties": {"requirements": {"type": "array", "items": {
    "type": "object", "additionalProperties": False, "required": ["line", "text", "type", "kind", "workload", "number", "unit"],
    "properties": {"line": {"type": "integer"}, "text": {"type": "string"},
                   "type": {"type": "string", "enum": ["functional", "infrastructure"]},
                   "kind": {"type": "string", "enum": KINDS},
                   "workload": {"type": "string", "enum": ["chat_drafts", "nightly_tags", "both"]},
                   "number": {"type": ["number", "null"]}, "unit": {"type": ["string", "null"]}}}}}}


def offline_script():
    R = lambda line, text, typ, kind, wl, num=None, unit=None: dict(line=line, text=text, type=typ, kind=kind, workload=wl, number=num, unit=unit)
    reqs = [R(1, "Draft a reply for the agent during live chat", "functional", "capability", "chat_drafts"),
            R(1, "First words of the draft within 2 seconds", "infrastructure", "latency", "chat_drafts", 2, "seconds"),
            R(2, "Tag each ticket with a category every night", "functional", "capability", "nightly_tags"),
            R(3, "About 3,000 tickets a day", "infrastructure", "volume", "both", 3000, "tickets per day"),
            R(4, "Spend under USD 1,000 a month", "infrastructure", "budget", "both", 1000, "USD per month"),
            R(5, "Inference must run in the US only", "infrastructure", "data_location", "both"),
            R(6, "Bill through the AWS account", "infrastructure", "billing", "both"),
            R(7, "Drafts should be accurate", "infrastructure", "quality", "chat_drafts")]
    return [K.msg([K.thinking(), K.text(json.dumps({"requirements": reqs}))], in_tok=900, out_tok=520)]


def monthly(model, tokens, per_day, batch=False, us_only=False):
    pin, pout = K.PRICES[model]
    usd = per_day * 30 * (tokens[0] * pin + tokens[1] * pout) / 1e6
    return usd * (0.5 if batch else 1) * (1.1 if us_only else 1)   # batches 50% off; US-only inference 1.1x


def decide(reqs):
    """Turn requirements into design choices. Each choice records the requirement that forced it."""
    find = lambda kind, wl=None: [r for r in reqs if r["kind"] == kind and (wl is None or r["workload"] in (wl, "both"))]
    num = lambda kind, wl=None: next((r["number"] for r in find(kind, wl) if r["number"] is not None), None)
    secs = lambda wl: [r for r in find("latency", wl) if r["number"] is not None and "sec" in str(r["unit"]).lower()]
    d = {"why": [], "flags": []}
    lat, vol, budget = num("latency", "chat_drafts"), num("volume"), num("budget")
    us_only = any("US" in (r["text"] + str(r["unit"])).upper() for r in find("data_location"))
    aws = any("AWS" in r["text"].upper() for r in find("billing"))
    d["drafts_mode"] = "realtime, streamed" if lat is not None else "batch"
    d["why"].append((f"latency {lat}s on chat drafts", "Messages API with streaming: someone is waiting, so show the first words fast"))
    d["tags_mode"] = "realtime, streamed" if secs("nightly_tags") else "batch"   # a 9am deadline is hours away, not seconds
    d["why"].append(("nightly tags, read at 9am", "Message Batches at 50% price: nobody waits, most batches finish within an hour"))
    ok = [p for p, f in PLATFORMS.items() if f["batches"] and (f["us_only"] or not us_only) and (f["aws_bill"] or not aws)]
    d["platform"] = ok[0] if ok else None
    d["why"].append(("US-only inference + AWS billing + batches", f"{d['platform']}: Bedrock has no Message Batches and no inference_geo"))
    d["us_only"] = us_only
    if vol is None or budget is None:
        d["flags"].append("volume or budget has no number: the cost can't be sized. Ask for one.")
        return d
    for tier in TIERS:   # the strongest drafting model that still fits the budget
        total = monthly(tier, DRAFT, vol, us_only=us_only) + monthly("claude-haiku-5-5", TAG, vol, batch=True, us_only=us_only)
        if total <= budget:
            d.update(drafts_model=tier, tags_model="claude-haiku-5-5", monthly=total)
            break
    d["why"].append((f"{vol:.0f}/day and USD {budget:.0f}/month", f"drafts on {d.get('drafts_model')}, tags on Haiku: USD {d.get('monthly', 0):.0f}/month"))
    for r in reqs:
        if r["kind"] == "quality" and r["number"] is None:
            d["flags"].append(f"line {r['line']} '{r['text']}' is not measurable: agree a target score on a test set first")
    return d


def violations(design, reqs, vol, budget):
    """Score any design against the requirements. Returns the requirements it breaks."""
    v = []
    p = PLATFORMS[design["platform"]]
    cost = monthly(design["drafts_model"], DRAFT, vol, us_only=p["us_only"] and design["us_only"]) + \
        monthly(design["tags_model"], TAG, vol, batch=design["tags_mode"] == "batch", us_only=p["us_only"] and design["us_only"])
    if cost > budget: v.append(f"budget: USD {cost:.0f}/month > USD {budget:.0f}")
    if any(r["kind"] == "data_location" for r in reqs) and not p["us_only"]: v.append(f"data location: {design['platform']} can't pin inference to the US")
    if design["tags_mode"] == "batch" and not p["batches"]: v.append(f"batch: {design['platform']} has no Message Batches")
    if any(r["kind"] == "latency" for r in reqs) and "streamed" not in design["drafts_mode"]: v.append("latency: nothing appears until the whole draft is done")
    return v


def main():
    args = K.parse(__doc__.splitlines()[1], lambda p: p.add_argument("--naive", action="store_true"))
    K.title("Lab 04", "Requirements to design", K.mode(args))
    client = K.client(args, offline_script())

    K.step("1. Claude splits the brief into requirements (structured output, one item per requirement)")
    resp = K.call(client.messages.create, model=args.model, max_tokens=4000, output_config={"effort": "low", "format": {"type": "json_schema", "schema": SCHEMA}},
                  system="You are a solutions analyst. Split the brief into single requirements. A line can hold a functional requirement (what the system does) "
                         "and an infrastructure requirement (how it must behave: latency, volume, budget, data location, billing, quality). "
                         "Give each its own item. Set number only when the brief states a number; otherwise null.",
                  messages=[{"role": "user", "content": f"<brief>\n{BRIEF}\n</brief>"}])
    if resp.stop_reason != "end_turn":
        sys.exit(f"stop_reason {resp.stop_reason}: the JSON may be incomplete, so it isn't parsed.")
    reqs = json.loads(K.text_of(resp))["requirements"]
    for r in reqs:
        K.show(f"  line {r['line']} {r['type'][:5]:5} {r['kind']:13}", r["text"] + (f"  [{r['number']:g} {r['unit']}]" if r["number"] is not None else ""))

    K.step("2. Each requirement decides a design choice")
    d = decide(reqs)
    for cause, choice in d["why"]:
        K.show(f"  {cause}", choice)
    for f in d["flags"]:
        print(K.YELLOW(f"  FLAG {f}"))
    kinds = {r["kind"] for r in reqs}
    vol = next((r["number"] for r in reqs if r["kind"] == "volume" and r["number"]), 3000)
    budget = next((r["number"] for r in reqs if r["kind"] == "budget" and r["number"]), 1000)
    right = dict(platform=d["platform"], drafts_mode=d["drafts_mode"], drafts_model=d.get("drafts_model", TIERS[-1]),
                 tags_mode=d["tags_mode"], tags_model="claude-haiku-5-5", us_only=d["us_only"])
    K.show("design", right)
    v_right = violations(right, reqs, vol, budget)

    if args.naive:
        K.step("3. The tempting design: the biggest model, realtime for everything, on Bedrock")
        naive = dict(platform="Amazon Bedrock", drafts_mode="realtime", drafts_model="claude-opus-5-5", tags_mode="realtime", tags_model="claude-opus-5-5", us_only=False)
        for x in violations(naive, reqs, vol, budget) or ["none"]:
            print(K.RED(f"  BREAKS {x}"))

    K.step("evidence")
    K.show("estimated spend for this run (USD)", f"{K.cost(resp.usage, args.model):.5f}")
    K.check({r["type"] for r in reqs} == {"functional", "infrastructure"}, "the brief was split into functional and infrastructure requirements")
    K.check({"latency", "volume", "budget", "data_location", "billing"} <= kinds, "latency, volume, budget, data location and billing were each found")
    K.check(any("not measurable" in f for f in d["flags"]), "the vague 'accurate' requirement was flagged as not measurable")
    K.check(d["platform"] == "Claude Platform on AWS", "US-only + AWS billing + batches left exactly one platform: Claude Platform on AWS")
    K.check(not v_right, f"the chosen design breaks no requirement (USD {d.get('monthly', 0):.0f}/month)")
    K.finish("Find the hard constraint first (budget, latency, data location, billing). It removes most options before you pick a model.")


if __name__ == "__main__":
    main()
