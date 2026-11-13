#!/usr/bin/env python3
"""Lesson Plan for C1098 (non-WSQ): cover, version record, TOC, overview, outcomes, two timetables,
one section per topic with slide numbers, learning reinforcement, resources. No assessment.
Run after the deck: python3 build/docs/build_lp.py"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent))
from docw import W  # noqa: E402
import course as CO  # noqa: E402

SM = json.loads((HERE.parent / "slide_map.json").read_text())
DOMS = CO.domains(); LABS = CO.labs(); LAB = {l["id"]: l for l in LABS}
TOT = SM["named"]["total"]; CLOSE = SM["named"]["close"]
rng = lambda a, b: f"{a}" if a == b else f"{a}–{b}"
tr = lambda d: SM["topic"][str(d)]
sk = lambda k: SM["skill"][k]
ls = lambda i: SM["lab"][str(i)]


def check_day(day, n):
    t = sum(CO.mins(b) for b in day if b["kind"] != "lunch")
    if t != 450: raise SystemExit(f"Day {n} is {t} minutes of instruction, not 450")


def block_slides(b):
    if b["kind"] == "admin": return f"1–{tr(1)[0] - 1}"
    if b["kind"] == "recap": return f"{CLOSE}–{TOT}"
    if b["skills"]:
        a = sk(b["skills"][0])[0]; z = sk(b["skills"][-1])[1]
        if b["skills"][0].endswith(".1"): a = tr(b["domain"])[0]
        d = next(x for x in DOMS if x.DOMAIN == b["domain"])
        if b["skills"][-1] == list(d.SKILLS)[-1]: z = tr(b["domain"])[1]
        return rng(a, z)
    return "–"


def rows(day):
    out = []
    for b in day:
        method = {"admin": "Interactive presentation, guided setup", "topic": "Concept slides, exam-style question, hands-on lab, discussion",
                  "lunch": "–", "recap": "Practice exam, discussion"}[b["kind"]]
        name = b["name"]
        if b["skills"]:
            name += "\nSkills " + ", ".join(b["skills"]) + (". " + CO.lab_ids(CO.block_labs(b)) + " in class" if CO.block_labs(b) else "")
        if b["note"]: name += "\n" + b["note"]
        out.append([f"{b['start']}–{b['end']}", "0" if b["kind"] == "lunch" else str(CO.mins(b)), name, method, block_slides(b) if b["kind"] != "lunch" else "–"])
    return out


check_day(CO.DAY1, 1); check_day(CO.DAY2, 2)
w = W("Lesson Plan", CO.VERSION, CO.VERSIONS)
w.h("Course Overview")
w.p(f"You run this course from the slides: concept, then an exam-style question, then a lab the learners run on their own laptops, then the next concept. "
    f"Every lab uses the same fictional company, Kestrel Outfitters, so the support desk grows from one API call to a secured, budgeted, tool-using system. "
    f"Slide numbers below refer to trainer deck v{CO.VERSION} ({TOT} slides).")
w.table(["Item", "Detail"], [["Course title", CO.TITLE], ["Course code", CO.CODE], ["Duration", CO.DURATION],
                             ["Delivery", "Facilitated classroom. Each topic alternates concept slides, an exam-style question and a hands-on lab"],
                             ["Certification", "Prepares learners for Anthropic's Claude Certified Developer – Foundations exam (CCDV-F), exam guide v1.0: 53 items, 120 minutes, scaled pass mark 720"],
                             ["Learners", "Software engineers, technical leads and AI engineers with Python or TypeScript, REST and command-line experience"]], (1.6, 4.9))
w.h("Learning Outcomes")
w.p("By the end of this course, participants will be able to:")
w.bullets([f"**LO{d.DOMAIN}** ({d.NAME}, {d.WEIGHT}% of the exam): {d.LO}" for d in DOMS])
w.h("Daily Schedule", page_break=True)
core = [l for l in LABS if l["core"]]
w.p(f"{len(core)} labs run in class. The other {len(LABS) - len(core)} are self-practice; each still has its own slides and its own folder. "
    "Labs are numbered by domain (Lab 1.1 to Lab 8.5) and live in one folder per domain. Each domain starts from one plain API call and builds up to its tasks. "
    "Every lab is a curl or Python script run on Claude Haiku 5.5, with the API key read from labs/.env.")
WD = (0.95, 0.5, 2.9, 1.35, 0.8)
w.h("Day 1", 2); w.table(["Time", "Min", "Topic / Activity", "Method", "Slides"], rows(CO.DAY1), WD)
w.p("Day 1 total: 450 minutes (7.5 hours) of instruction, excluding a 30-minute lunch.")
w.h("Day 2", 2); w.table(["Time", "Min", "Topic / Activity", "Method", "Slides"], rows(CO.DAY2), WD)
w.p("Day 2 total: 450 minutes (7.5 hours) of instruction, excluding a 30-minute lunch.")
w.h("Opening · Slides 1–" + str(tr(1)[0] - 1), page_break=True)
w.p("Welcome, trainer introduction, ground rules and where the course material is. Then the exam: 53 items in 120 minutes, the eight domain weights, "
    "where the points are (Domain 2 is a third of the exam; a fifth is general software engineering), mechanisms that appear in several domains, and the "
    "7 December 2026 exam update. Finish with setup: every learner builds the uv environment in `labs` (`uv venv`, then `uv pip install -r requirements.txt`), "
    "copies `.env.example` to `.env` with their API key, and checks it with `bash call.sh` from Lab 1.1.")
for d in DOMS:
    a, z = tr(d.DOMAIN)
    mine = [l for l in LABS if l["domain"] == d.DOMAIN]
    w.h(f"Topic {d.DOMAIN}: {d.NAME} · Slides {a}–{z}", page_break=True)
    w.p(f"{d.WEIGHT}% of the exam. {len(d.SKILLS)} skill{'s' if len(d.SKILLS) > 1 else ''}, {len(mine)} lab{'s' if len(mine) > 1 else ''}, "
        f"{sum(l['core'] for l in mine)} in class. Divider on slide {a}, topic map on slide {a + 1}, recap (best answer vs tempting answer) on slide {z}. {d.FOCUS}")
    w.p(f"**Learning outcome LO{d.DOMAIN}:** {d.LO}")
    for k, v in d.SKILLS.items():
        sa, sz = sk(k)
        w.h(f"Skill {k} {v['name']} ({v['weight']}%) · Slides {rng(sa, sz)}", 2)
        w.p("Concept slides: " + "; ".join(f"“{s['title']}”" for s in v["slides"]) + ".", after=3)
        for l in [x for x in mine if x["skill"] == k]:
            q, s_ = ls(l["id"])
            w.p(f"**Lab {l['id']}** · slides {q}–{s_} · {'in class' if l['core'] else 'self-practice'}, about {l['minutes']} minutes · `labs/{l['folder']}`. "
                f"{l['title']}. Learners pick an answer on slide {q} before you reveal {l['answer']} on slide {s_}.", after=3)
w.h("Learning Reinforcement", page_break=True)
w.p("Learning is reinforced in four ways during and after class:")
w.bullets(["**Exam-style questions:** every lab opens with an original question in the exam's style. Learners commit to an answer before the reveal, then the speaker notes explain why each wrong option fails.",
           "**Evidence, not opinion:** every lab prints what Claude actually returned: content blocks, stop_reason, tokens and cost. Ask learners to read one field aloud and say what would change it, then do the README's Change one thing.",
           "**Topic recaps:** each topic closes with a best-answer-versus-tempting-answer slide. Use it as a two-minute quiz: cover the right-hand columns and ask the room.",
           f"**Practice exam and plan:** on Day 2 learners start the timed practice exam ({CO.PRACTICE_URL}) and leave with a four-week study plan in weight order."])
w.h("Resources Required")
w.bullets([f"Trainer deck v{CO.VERSION} ({TOT} slides, PPTX) with speaker notes, and the learner slides (PDF).",
           f"Learner Guide v{CO.VERSION} and the `labs` folder ({len(LABS)} labs in eight domain folders, each lab with its scripts and a step-by-step README).",
           "A laptop per learner with internet access, `uv` (https://docs.astral.sh/uv/), `curl`, and Git Bash or WSL on Windows for the `.sh` scripts.",
           "A Claude Console API key per learner (or a shared workspace key with a spend limit and an expiry), pasted into `labs/.env`. A claude.ai Pro or Max plan does not include API usage.",
           "Claude Code installed (native installer) for Topic 3 and Lab 7.3. With ANTHROPIC_API_KEY set, `claude -p` bills the same key.",
           "A small API budget: every lab uses `claude-haiku-5-5` ($0.10 / $0.50 per million tokens), and a run usually costs well under 2 US cents.",
           "Projector, whiteboard and markers."])
pdf, total = w.finish(Path(CO.ROOT) / "courseware" / f"{CO.LP}.docx")
print("LP pages", total, pdf)
