#!/usr/bin/env python3
"""Learner Guide for C1098: cover, version record, TOC, how to use, setup, the exam, one chapter per topic
(each skill: guide wording, explanation, diagram from the deck, key points, traps, then its labs with the
steps from each lab README, then check-yourself), exam-day strategy, study plan, glossary, sources.
Run after the deck and its PDF exist: python3 build/docs/build_lg.py"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent))
from docw import W  # noqa: E402
import course as CO  # noqa: E402
import fitz  # noqa: E402

ROOT = Path(CO.ROOT)
SM = json.loads((HERE.parent / "slide_map.json").read_text())
DOMS = CO.domains(); LABS = CO.labs()
DECK_PDF = ROOT / "courseware" / f"{CO.DECK}.pdf"
IMG = HERE / "img"; IMG.mkdir(exist_ok=True)
deck = fitz.open(DECK_PDF)


def diagram(k):
    """The skill's first concept slide, cropped to its body, as a JPEG."""
    p = IMG / f"skill-{k}.jpg"
    pg = deck[SM["skill"][k][0] - 1]; u = pg.rect.width / 13.333
    pg.get_pixmap(dpi=125, clip=fitz.Rect(0.3 * u, 1.5 * u, 13.05 * u, 6.92 * u)).save(str(p), jpg_quality=82)
    return p


def readme_parts(folder):
    rp = ROOT / "labs" / folder / "README.md"
    if not rp.exists():
        return [], "", ""
    t = rp.read_text()
    sec = lambda name: (re.search(rf"^## {name}\s*\n(.*?)(?=^## |\Z)", t, re.S | re.M) or [None, ""])[1].strip()
    steps = [re.sub(r"^\d+\.\s+", "", l).strip() for l in sec("Steps").splitlines() if re.match(r"^\d+\.\s", l)]
    run = re.search(r"```(?:bash|sh)?\n(.*?)```", sec("Run it"), re.S)
    change = sec("Change one thing").replace("\n", " ").strip()
    return steps, (run.group(1).strip() if run else ""), change


w = W("Learner Guide", CO.VERSION, CO.VERSIONS, md=True)
w.h("How to Use This Guide")
w.p("This guide is your companion for the two days and your reference afterwards. Each topic is one exam domain. Inside it, each skill follows the same rhythm "
    "as the slides: what the exam guide measures, the idea explained, a diagram, the points to remember, the traps the exam sets, then the lab that lets you "
    "prove it on a working system.")
w.p("**A lab** is a small, runnable exercise: a curl script, a Python script, or both, with a step-by-step README. Labs are numbered by exam domain, "
    "Lab 1.1 to Lab 8.5, and each domain starts from one plain API call and builds up to the tasks the exam guide lists. All labs use the same fictional "
    f"company, Kestrel Outfitters, an outdoor-gear shop whose support desk you build up across the course. There are {len(LABS)} labs: "
    f"{sum(l['core'] for l in LABS)} run in class and the rest are for self-practice. Each lab ends with an exam-style question.")
w.p("**The questions are original.** They were written for this course from the exam guide's skill statements, in the exam's style. They teach the reasoning; "
    "they are not real exam items.")
w.h("Before You Start")
w.p("Fifteen minutes here saves every lab later. You need `uv`, which installs Python and the packages; a Claude API key; `curl`, which macOS, Linux and "
    "Windows 10 or later already have; and, for Topic 3 and Lab 7.3, Claude Code.")
w.numbered(["Install uv: https://docs.astral.sh/uv/ (Mac or Linux: `curl -LsSf https://astral.sh/uv/install.sh | sh`).",
            "Create an API key in the Claude Console (https://platform.claude.com/settings/keys). Give it an expiry and put its workspace on a spend limit. A claude.ai Pro or Max plan does not include API usage.",
            "In the `labs` folder, build the environment: `uv venv --python 3.12`, activate it, then `uv pip install -r requirements.txt`. This installs the Anthropic SDK, the Claude Agent SDK, the MCP SDK and python-dotenv at pinned versions.",
            "Copy `.env.example` to `.env` and paste your key after `ANTHROPIC_API_KEY=`. Git ignores `.env`, so the key never reaches your repository.",
            "Check it: in `labs/domain-1-agents-and-workflows/lab-1-first-api-call`, run `bash call.sh`, then `python first_call.py`. Both should print a reply and `stop_reason: end_turn`.",
            "For Topic 3 and Lab 7.3, install Claude Code with the native installer (https://code.claude.com/docs/en/setup). With ANTHROPIC_API_KEY set, `claude -p` bills that key."])
w.code("cd labs\nuv venv --python 3.12\nsource .venv/bin/activate          # Windows: .venv\\Scripts\\Activate.ps1\n"
       "uv pip install -r requirements.txt\ncp .env.example .env                # then paste your key into .env\n"
       "cd domain-1-agents-and-workflows/lab-1-first-api-call\nbash call.sh\npython first_call.py")
w.box("**No key in any file you share.** Python scripts load the key with `load_dotenv()` and the SDK reads `ANTHROPIC_API_KEY` from the environment; "
      "the curl scripts source `labs/env.sh`, which reads the same `.env`. Never paste the key into code, a prompt, CLAUDE.md or a commit.")
w.p("**Spend.** Every lab uses `claude-haiku-5-5` ($0.10 input / $0.50 output per million tokens). A run usually costs well under 2 US cents, and the whole lab set "
    "costs a few US cents per learner.")
w.p("**On Windows,** run the `.sh` scripts in Git Bash or WSL; the Python scripts run in any terminal with the environment active. Run scripts from a terminal "
    "in the lab's folder, not the editor's Run button, so they find their files and the environment.")

w.h("The CCDV-F Exam", page_break=True)
w.p("The Claude Certified Developer – Foundations certification validates that you can build, integrate and ship production-grade applications, agents and "
    "workflows on Anthropic's Claude platform at a foundational level (exam guide v1.0, effective July 2026).")
w.table(["Item", "Detail"], [list(r) for r in CO.EXAM], (1.6, 4.9))
w.table(["Domain", "Weight", "Skills", "Topic"], [[d.NAME, f"{d.WEIGHT}%", ", ".join(v["name"] for v in d.SKILLS.values()), f"Topic {d.DOMAIN}"] for d in DOMS], (1.7, 0.7, 3.2, 0.9))
w.box("**The exam changes on 7 December 2026.** Anthropic's Partner Academy says updated guides arrive on 17 November 2026. If you test on or after 7 December, "
      "compare the new blueprint with this course's eight topics. Registration is through the Partner Academy and Pearson VUE: " + CO.GUIDE_URL, fill="F8E6E3")
w.p("**Where the points are.** Domain 2 alone is 33.1%, and its Claude Application Design skill (8.6%) is the heaviest on the exam. The eight heaviest of the 25 skills "
    "carry 48.9%. About 19.7% is general engineering (Software Engineering Foundations, Technical Fundamentals, Understanding Requirements, Systems Life Cycle).")
w.p("**Guide versus live docs.** Some v1.0 wording predates current API behaviour: on API version 2026-10-21, `temperature`, `top_p` and `top_k` return a 400; "
    "`budget_tokens` is replaced by adaptive thinking and effort; custom commands have merged into skills; forced `tool_choice` returns a 400 on Opus 5.5, Sonnet 5.5 "
    "and Fable 5.x. Know both the older pattern and the current one, and answer the question the item actually asks.")

for d in DOMS:
    mine = [l for l in LABS if l["domain"] == d.DOMAIN]
    w.h(f"Topic {d.DOMAIN}: {d.NAME}", page_break=True)
    w.p(f"**{d.WEIGHT}% of the exam.** {d.SUB}")
    w.p(f"**Learning outcome:** {d.LO}")
    for k, v in d.SKILLS.items():
        w.h(f"Skill {k} {v['name']} ({v['weight']}%)", 2)
        w.box(f"**What the exam guide measures:** “{v['guide']}”")
        for para in v["lg"]["summary"].split("\n\n"):
            w.p(para)
        w.image(diagram(k), v["slides"][0]["title"], width=6.3)
        w.p("**Remember**", after=2); w.bullets(v["lg"]["points"])
        w.table(["Tempting answer", "Why it fails, and what to pick"], [list(t) for t in v["lg"]["traps"]], (2.6, 3.9))
        for l in [x for x in mine if x["skill"] == k]:
            steps, run, change = readme_parts(l["folder"])
            w.h(f"Key Concepts for Lab {l['id']}: {l['title']}", 3)
            w.p(f"Folder `labs/{l['folder']}` · {'in class' if l['core'] else 'self-practice'} · about {l['minutes']} minutes. "
                f"{l['goal']} Files: " + ", ".join(f"`{f}`" for f in l["files"]) + ".")
            w.p(f"**The question.** {l['question']}", after=3)
            w.bullets([f"**{k_}.** {t}" for k_, t in sorted(l["options"].items())])
            w.p(f"**Answer: {l['answer']}.** {l['why']}")
            w.table(["In this lab", "What it means"], [["Tempting design", l["trap"]], ["Right design", l["fix"]], ["What you will see", l["see"]]], (1.6, 4.9))
            if run: w.code(run)
            if steps: w.p("**Steps**", after=2); w.numbered(steps)
            if change: w.p(f"**Change one thing.** {change}")
        w.p("**Check yourself**", after=2)
        for q, a in v["lg"]["check"]:
            w.p(f"**Q.** {q}", after=1); w.p(f"**A.** {a}", after=6)
    w.h(f"Topic {d.DOMAIN} recap: best answer versus tempting answer", 2)
    w.table(["The situation", "Best answer", "Tempting, and wrong"], [list(r) for r in d.RECAP], (2.0, 2.3, 2.2))

w.h("Exam-Day Strategy", page_break=True)
w.p("The three official sample answers follow four rules. Use them to cut four plausible options down to two, then pick.")
w.numbered(["**Find the stated constraint.** Cost, latency, reuse, audit, data residency. The right option answers that one, not a different virtue.",
            "**Enforce in code, don't ask in a prompt.** Money, deletion and data leaving the system need a hook, gate or permission.",
            "**Untrusted text is data, never instructions.** Tickets, web pages and tool output must not be able to trigger sensitive actions.",
            "**Prefer the simplest design that works.** One call before a workflow; a workflow before an agent; the API before a framework."])
w.p(f"About 2 minutes 16 seconds per item. Multiple-response items say how many to pick. Practise under time: {CO.PRACTICE_URL}")
w.h("Four-Week Study Plan")
w.table(["Week", "Focus", "Build"], [["1", "Domain 2: API mechanics, streaming, batch, application design, configuration", "A small app with streaming and a batch job"],
                                     ["2", "Domains 1 and 8", "A tool loop, then the same tool as an MCP server"],
                                     ["3", "Domains 5 and 6", "Caching, usage logging, two models and effort levels, output validation"],
                                     ["4", "Domains 7, 3, 4 and software engineering gaps", "A hook and permissions, an injection test on your own app, a trace read end to end"],
                                     ["Then", "Practice exam, then revisit every miss", "Re-check the blueprint if you test on or after 7 December 2026"]], (0.6, 3.0, 2.9))
w.h("Practice Exam")
w.p("Finish the course with a full, timed practice exam in the CCDV-F format: 53 items in 120 minutes, weighted like the official blueprint, with an explanation for every option.")
w.box(f"**Practice exam:** {CO.PRACTICE_URL}")
w.numbered(["Sit it under exam conditions: 120 minutes, no notes, one sitting.",
            "Read every explanation, for the items you got right as well as the ones you missed.",
            "For each miss, find its domain and rerun that domain's labs (Lab 1.1 to Lab 8.5), starting with the lab's Exam angle.",
            "Retake it until you score 80% or more, then book the exam."])
w.h("Glossary")
GL = [("Adaptive thinking", "Claude decides when and how much to think. Set with `thinking: {type: \"adaptive\"}`; depth is tuned with effort."),
      ("Agent", "A loop in which the model chooses the next step, usually a tool call, from what it has found so far."),
      ("Batch (Message Batches API)", "Asynchronous requests at 50% of the price; most finish within an hour, all within 24 hours; results arrive in any order, keyed by custom_id."),
      ("Cache read / cache write", "Prompt caching bills a prefix write at 1.25x (5-minute TTL) or 2x (1-hour) and later reads at about 0.1x of the input price."),
      ("CLAUDE.md", "Instructions Claude Code loads into every session, from user, project and directory levels."),
      ("Compaction", "Summarising older conversation turns so a long run fits in the context window."),
      ("Effort", "`output_config.effort`: low to max. Trades thoroughness against tokens and latency within one model."),
      ("Hook", "Code that runs on an event such as PreToolUse, whatever the model decided. Used to enforce rules."),
      ("MCP", "Model Context Protocol: a standard for servers that expose tools, resources and prompts to Claude applications, over stdio or HTTP."),
      ("Prompt injection", "Instructions hidden in untrusted content (a ticket, web page or tool result) that try to steer the model."),
      ("Skill", "A folder with SKILL.md that Claude loads on demand: progressive disclosure of instructions and files."),
      ("stop_reason", "Why a response ended: end_turn, tool_use, max_tokens, stop_sequence, pause_turn or refusal. Agent loops branch on it."),
      ("Structured output", "`output_config.format` with a JSON schema, or a tool with `strict: true`, so the shape is guaranteed. Meaning still needs checking."),
      ("Subagent", "A separate agent with its own context window, tools and prompt, used to isolate noisy or parallel work."),
      ("tool_use / tool_result", "Claude's request to run a tool, and your reply carrying the result with the matching tool_use_id."),
      ("Workflow", "A system in which your code fixes the sequence of steps and the model works inside each step.")]
w.table(["Term", "Meaning"], [list(g) for g in GL], (1.8, 4.7))
w.h("Sources")
w.bullets(["Anthropic, Claude Certified Developer – Foundations Exam Guide, version 1.0 (effective July 2026).",
           "Anthropic Partner Academy, CCDV-F certification page: " + CO.GUIDE_URL,
           "Claude documentation: https://platform.claude.com/docs/en/ (models, pricing, Messages API, tools, caching, batches, streaming, structured outputs).",
           "Claude Code and Agent SDK documentation: https://code.claude.com/docs/en/",
           "Model Context Protocol: https://modelcontextprotocol.io/",
           "Anthropic Engineering: Building effective agents; Writing tools for agents; Effective context engineering for AI agents.",
           "Checked against the live documentation in November 2026. Prices and limits change: confirm on the official pages."])
pdf, total = w.finish(ROOT / "courseware" / f"{CO.LG}.docx")
import shutil  # the Markdown mirror lives at the repo root (house layout); the DOCX and PDF stay in courseware/
shutil.move(str(ROOT / "courseware" / f"{CO.LG}.md"), str(ROOT / f"{CO.LG}.md"))
print("LG pages", total, pdf)
