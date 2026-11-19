#!/usr/bin/env python3
"""C1098 CCDV-F trainer deck. Same component library and look as the CCAR-F deck (TGS-2026061312),
non-WSQ admin layer. Content comes from build/content/dN.py; metadata from build/course.py.
Usage: python3 build/deck/build_deck.py [OUT.pptx]"""
import os
import re
import sys
import json

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
from pptx import Presentation
from pptx.util import Inches, Pt
from lxml import etree
import deck_lib as D
from deck_lib import *
import slides_v27 as V27
import course as CO

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(CO.ROOT, "courseware", CO.DECK + ".pptx")
LOGO = os.path.join(HERE, "logo1.png")
DOMS = CO.domains()
LABS = CO.labs()
STEEL, OLIVE = C("2F5D8A"), C("4F7A3B")
DC = {1: ORANGE, 2: TEAL, 3: RUST, 4: GOLD, 5: RED, 6: VIOLET, 7: STEEL, 8: OLIVE}
CYCLE = [ORANGE, TEAL, VIOLET, GOLD, RUST, RED, STEEL, OLIVE]

p = Presentation(); p.slide_width = Inches(SW); p.slide_height = Inches(SH)
DIVIDERS = []
SMAP = {"topic": {}, "skill": {}, "lab": {}, "named": {}}
def here(): return len(p.slides)


def new(bg=CREAM):
    s = p.slides.add_slide(p.slide_layouts[6]); s.background.fill.solid(); s.background.fill.fore_color.rgb = bg
    D.CUR["n"] = len(p.slides); return s


def footer(s, dark=False):
    c = C("BDB9AE") if dark else GREY
    tb(s, L, 7.1, 6.0, 0.24, f"{CO.SHORT}  ·  {CO.CODE}", 10.5, c, name="footer course")
    tb(s, 6.8, 7.1, 5.2, 0.24, f"© {CO.ORG}  ·  UEN {CO.UEN}", 10.5, c, align=PP_ALIGN.RIGHT, name="footer copyright")
    tb(s, 12.1, 7.1, 0.7, 0.24, str(len(p.slides)), 10.5, c, bold=True, align=PP_ALIGN.RIGHT, name="footer page")


def notes_(s, text):
    if text: s.notes_slide.notes_text_frame.text = text


def page(kicker, title, sub="", col=ORANGE, notes=None):
    s = new(); rect(s, 0, 0, 0.12, SH, col, name="accent bar")
    tb(s, L, 0.26, R - L, 0.28, kicker, 14, col, bold=True, min_size=12.5, name="kicker")
    tb(s, L, 0.56, R - L, 0.62, title, 30, INK, "Cambria", True, min_size=23.5, anchor=MSO_ANCHOR.MIDDLE, name="title")
    if sub: tb(s, L, 1.2, R - L, 0.4, sub, 18, GREY, min_size=15, name="subtitle")
    footer(s); notes_(s, notes)
    return s


def divider(mark, kicker, title, sub, col, notes=None):
    s = new(); rect(s, 0, 0, 0.3, SH, col)
    tb(s, 0.85, 2.0, 7.6, 0.34, kicker, 16, col, bold=True)
    tb(s, 0.85, 2.42, 7.6, 1.9, title, 40, INK, "Cambria", True, min_size=30)
    tb(s, 0.85, 4.45, 7.6, 1.1, sub, 20, GREY, min_size=16)
    rect(s, 8.9, 1.5, 3.6, 3.6, DARK, None, MSO_SHAPE.ROUNDED_RECTANGLE, adj=0.08)
    tb(s, 9.0, 2.2, 3.4, 1.4, mark, 70, col if col != RED else C("E0705F"), "Cambria", True, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE, min_size=40)
    footer(s); notes_(s, notes); DIVIDERS.append(len(p.slides)); return s


def hero(s):
    rect(s, 9.75, 0.3, 3.2, 3.2, C("7A4A38"), None, MSO_SHAPE.OVAL); rect(s, 10.95, 4.75, 2.0, 2.0, C("2B5553"), None, MSO_SHAPE.OVAL)


# ---------------------------------------------------------------- concept slide kinds
def colored(items):
    return [(h, b, CYCLE[i % len(CYCLE)]) for i, (h, b) in enumerate(items)]


def render(sp, col, kicker):
    s = page(kicker, sp["title"], sp.get("sub", ""), col, notes=sp.get("notes"))
    k = sp["kind"]
    if k == "flow":
        flow_from(s, sp["nodes"], sp["edges"], cols=sp.get("cols", 4), rows=sp.get("rows", 3))
    elif k == "matrix":
        matrix(s, sp["headers"], sp["rows"], sp["widths"], size=sp.get("size", 15.5), hh=0.48)
    elif k == "compare":
        lt, lb = sp["left"]; rt, rb = sp["right"]
        compare(s, lt, lb, rt, rb, label=sp.get("label"), size=18)
    elif k == "tiles":
        tiles(s, colored(sp["items"]), cols=sp.get("cols", 2), size=17, hsize=16.5)
    elif k == "chevrons":
        cards = sp.get("cards") or []
        h = 2.0 if cards else 3.9
        chevrons(s, sp["steps"], y=BT + 0.45, h=h, size=18 if cards else 20)
        if cards:
            n = len(cards); w = (R - L - 0.15 * (n - 1)) / n; y = BT + 0.45 + h + 0.35
            for i, (hd, bd, c) in enumerate(colored(cards)):
                card(s, L + i * (w + 0.15), y, w, BB - y, hd, bd, c, size=16.5, hsize=15.5)
    elif k == "code":
        cards = sp.get("cards") or []; cmp_ = sp.get("compare")
        ch = 3.3 if cmp_ else BB - BT - 0.02
        code(s, L, BT + 0.02, 7.6, ch, sp["code"], 14.5, sp.get("code_head"), min_size=12.5)
        if cards:
            x = L + 7.8; w = R - x; gap = 0.12; hcard = (ch - gap * (len(cards) - 1)) / len(cards)
            for i, (hd, bd, c) in enumerate(colored(cards)):
                card(s, x, BT + 0.02 + i * (hcard + gap), w, hcard, hd, bd, c, size=15.5, hsize=15)
        if cmp_:
            compare(s, *cmp_, y=BT + ch + 0.17, h=BB - (BT + ch + 0.17), size=15.5)
    else:
        raise SystemExit(f"unknown slide kind {k}")
    return s


# ---------------------------------------------------------------- lab slides
def lab_question(l, col):
    s = page(f"LAB {l['id']}  ·  EXAM-STYLE QUESTION  ·  SKILL {l['skill']}  ·  PICK ONE BEFORE YOU RUN IT", l["title"], "", col,
             notes=lab_notes(l))
    y = 1.3; qh = 1.75
    rect(s, L, y, R - L, qh, WHITE, LINE); rect(s, L, y, 0.09, qh, col)
    g = grow(l["question"], 18, R - L - 0.5, qh - 0.2, maxgrow=3, fill=0.95) or 18
    tb(s, L + 0.28, y + 0.1, R - L - 0.5, qh - 0.2, l["question"], g, INK, anchor=MSO_ANCHOR.MIDDLE, min_size=14)
    oy = y + qh + 0.2; gap = 0.16; ow = (R - L - gap) / 2; oh = (BB - oy - gap) / 2
    for i, k in enumerate(sorted(l["options"])):
        x = L + (i % 2) * (ow + gap); yy = oy + (i // 2) * (oh + gap)
        rect(s, x, yy, ow, oh, WHITE, LINE)
        box(s, x + 0.15, yy + oh / 2 - 0.3, 0.6, 0.6, k, col, WHITE, 20, None, True, shape=MSO_SHAPE.OVAL, inset=0)
        t = l["options"][k]; gg = grow(t, 16.5, ow - 1.15, oh - 0.2, maxgrow=3, fill=0.95) or 16.5
        tb(s, x + 0.95, yy + 0.1, ow - 1.15, oh - 0.2, t, gg, INK, anchor=MSO_ANCHOR.MIDDLE, min_size=13.5)
    return s


def lab_slide(l, col):
    when = "IN CLASS" if l["core"] else "SELF-PRACTICE"
    s = page(f"LAB {l['id']}  ·  SKILL {l['skill']}  ·  ANSWER {l['answer']}  ·  {when}  ·  ABOUT {l['minutes']} MIN", l["title"], "", col, notes=lab_notes(l))
    y = 1.32; w = (R - L - 0.8) / 3; gap = 0.4
    cmds = "\n".join("$ " + c for c in l["cmds"])
    ch = max(1.32, 0.56 + 0.3 * (cmds.count("\n") + 1)); yc = BB - ch; h = yc - 0.2 - y
    tri = [("✗  " + l["trap"], ROSE, RED), ("✓  " + l["fix"], MINT, TEAL), (l["see"], SAND, GOLD)]
    for i, (t, fill, c) in enumerate(tri):
        x = L + i * (w + gap)
        rect(s, x, y, w, h, fill, c, MSO_SHAPE.RECTANGLE, 1.5); rect(s, x, y, w, 0.1, c)
        g = grow(t, 21, w - 0.44, h - 0.3, maxgrow=3, fill=0.92) or 21
        tb(s, x + 0.22, y + 0.18, w - 0.44, h - 0.28, t, g, INK, anchor=MSO_ANCHOR.MIDDLE, min_size=15)
        if i < 2: arrow(s, x + w + 0.03, y + h / 2, x + w + gap - 0.03, y + h / 2, GREY, 2.5)
    box(s, L, yc, 2.45, ch, f"**Lab {l['id']}**\nDomain {l['domain']} · lab {l['n']}", col, WHITE, 15, None, shape=MSO_SHAPE.RECTANGLE, min_size=13.5)
    code(s, L + 2.45, yc, R - L - 2.45, ch, cmds, 15, f"labs/{l['folder']}/", min_size=12)
    return s


def lab_notes(l):
    o = [f"Lab {l['id']} · Skill {l['skill']} · folder labs/{l['folder']} · {'in class' if l['core'] else 'self-practice'}, about {l['minutes']} minutes.", "",
         "Original exam-style question written for this course from the exam guide. It is not a real exam item.", "", l["question"], ""]
    o += [f"{k}. {v}" for k, v in sorted(l["options"].items())]
    o += ["", f"Answer: {l['answer']}. {l['why']}", ""] + [f"Why {k} fails: {v}" for k, v in sorted(l["wrong"].items())]
    o += ["", "Goal: " + l["goal"], "Files: " + ", ".join(l["files"]), "Run: " + " ; ".join(l["cmds"]),
          "Run from the lab folder with the labs .venv active. Every call uses claude-haiku-5-5 and reads ANTHROPIC_API_KEY from labs/.env. The README in the folder has the step-by-step instructions."]
    return "\n".join(o)


# ---------------------------------------------------------------- 1 cover
s = new(DARK); hero(s)
rect(s, 0.85, 0.5, 0.95, 0.95, WHITE, None, MSO_SHAPE.ROUNDED_RECTANGLE, adj=0.15); s.shapes.add_picture(LOGO, Inches(0.97), Inches(0.62), Inches(0.71), Inches(0.71))
tb(s, 0.9, 1.62, 7.5, 0.34, f"COURSE CODE  ·  {CO.CODE}", 16, C("E89877"), bold=True)
tb(s, 0.85, 2.0, 8.7, 2.3, "Claude Certified Developer – Foundations (CCDV-F) Exam Prep", 44, WHITE, "Cambria", True, min_size=36)
tb(s, 0.9, 4.35, 8.6, 0.5, f"Trainer: {CO.TRAINER}   ·   Version {CO.DECK_VERSION}   ·   {CO.DECK_DATE.replace('November', 'Nov')}", 19, C("E6E2D8"))
tb(s, 0.9, 5.4, 8.5, 0.8, f"{CO.ORG}\nUEN: {CO.UEN}", 20, WHITE, bold=True)
tb(s, 0.9, 6.55, 9.2, 0.3, "www.tertiarycourses.com.sg   |   enquiry@tertiaryinfotech.com   |   +65 6100 0613", 15, C("C9C5BA"))
tb(s, 0.9, 7.0, 6.0, 0.28, f"© {CO.ORG}", 12, C("C9C5BA"))
notes_(s, f"{CO.TITLE}, course code {CO.CODE}, version {CO.DECK_VERSION}. Built against the CCDV-F exam guide v1.0 (effective July 2026). "
          "Anthropic has said the exam's content changes on 7 December 2026, with updated guides from 17 November 2026: check which side of that date your learners will test.")

# ---------------------------------------------------------------- 2-6 welcome
s = page("YOUR TRAINER · GENERAL", "About the Trainer", "", GREY); V27.trainer_general(s)
s = page("YOUR TRAINER", "About the Trainer", "", ORANGE); V27.trainer_alfred(s)
s = page("ICE-BREAKER", "Let's Know Each Other", "Sixty seconds each. Your answers shape which labs we go deep on.")
tiles(s, [("Who you are", "Your name, organisation and role", ORANGE), ("What you've built", "Anything with the Claude API, Claude Code, MCP or another LLM", TEAL),
          ("What you want", "The Claude app you want running after this course", VIOLET), ("The exam", "Sitting CCDV-F? When, and before or after 7 December?", GOLD)], cols=2, size=19, hsize=17)
s = page("HOUSEKEEPING", "Ground Rules", "Six habits that make two days of live labs work.")
tiles(s, [("Phone on silent", "Your agents can be noisy. Your phone shouldn't be.", ORANGE), ("Ask anything", "No question is too small", TEAL),
          ("Agree to disagree", "Mutual respect, always", VIOLET), ("One conversation", "One person talks at a time", GOLD),
          ("Be punctual", "Back from lunch on time", RUST), ("Run it yourself", "Every lab, on your own laptop, before you trust the answer", RED)], cols=2, size=18, hsize=16.5)
s = page("COURSE MATERIAL", "Download the Course Material", "Slides, Learner Guide, Lesson Plan and every lab, in two places.", TEAL)
chevrons(s, ["Open this course's page on tertiarycourses.com.sg", "Go to Courseware", "Download the Learner Slides, Learner Guide and labs", "Or clone the course repository from GitHub"], y=BT + 0.45, h=2.3, size=19)
card(s, L, BT + 3.2, R - L, BB - BT - 3.2, "Course repository", CO.REPO.replace("https://", "") + "\nThe labs folder runs as-is: open a terminal in it and follow labs/README.md.", TEAL, size=18, hsize=16)


# ---------------------------------------------------------------- 7-8 lesson plan
def day_rows(day):
    rows = []
    for b in day:
        rows.append([f"{b['start']} to {b['end']}", b["name"], CO.lab_ids(CO.block_labs(b)) if b["kind"] == "topic" else ("Setup check" if b["kind"] == "admin" else "")])
    return rows
s = page("COURSE OUTLINE", "Lesson Plan · Day 1", "Each topic alternates concept and lab. Nothing waits until the end.")
matrix(s, ["Time", "Session", "Labs in class"], day_rows(CO.DAY1), [2.3, 6.6, 3.35], size=16, hh=0.44)
s = page("COURSE OUTLINE", "Lesson Plan · Day 2", "Practice exam and exam strategy close the course.")
matrix(s, ["Time", "Session", "Labs in class"], day_rows(CO.DAY2), [2.3, 6.6, 3.35], size=16, hh=0.44)

# ---------------------------------------------------------------- 9-10 outcomes and method
s = page("LEARNING OUTCOMES  ·  ONE PER EXAM DOMAIN", "What you will be able to build", "")
rows = [[f"LO{d.DOMAIN}", d.LO] for d in DOMS]
matrix(s, ["", "By the end of the course, you will be able to:"], rows, [0.9, 11.35], y=1.3, size=15, hh=0.38, min_size=12.5)
s = page("HOW YOU'LL LEARN", "Concept, question, lab, evidence", "Every skill runs the same loop, so the exam's way of asking becomes familiar.", VIOLET)
chevrons(s, ["Demonstrate: the concept on one slide", "Ask: an exam-style question, you pick", "Build: run the lab's curl or Python script", "Verify: read the evidence and checks", "Recap: best answer vs tempting answer"], y=BT + 0.45, h=2.4, size=17)
card(s, L, BT + 3.25, 6.05, BB - BT - 3.25, "Simple first, then the task", "Each domain starts from one plain API call and builds up to its exam tasks. Every lab runs on Claude Haiku 5.5.", TEAL, size=17)
card(s, L + 6.2, BT + 3.25, 6.05, BB - BT - 3.25, "Questions are original", "Written for this course from the exam guide. They teach the reasoning; they are not real exam items.", RED, size=17)

# ---------------------------------------------------------------- 11-14 the exam
s = page("CCDV-F · THE EXAM", "53 items, 120 minutes, 720 to pass", "About 2 minutes 16 seconds per item. Each item says how many answers to select.",
         notes="Exam guide v1.0 section 5. Registration is through the Anthropic Partner Academy and Pearson VUE; the Partner Academy says candidates need a company email on an organisation in the Claude Partner Network (check the live page before booking). Delivery in English or Japanese.")
y0, rh, lw, vw = BT, 0.5, 1.9, 5.15
for i, (k, v) in enumerate(CO.EXAM):
    y = y0 + i * rh
    rect(s, L, y, lw + vw, 0.012, LINE, name="rule")
    tb(s, L, y, lw - 0.1, rh, k, 15, GREY, anchor=MSO_ANCHOR.MIDDLE, min_size=13.5)
    tb(s, L + lw, y, vw, rh, v, 15, INK, anchor=MSO_ANCHOR.MIDDLE, min_size=13.5, bold=k in ("Items", "Time limit", "Passing score"))
x = L + lw + vw + 0.35; w = R - x
tb(s, x, y0, w, 0.36, "EIGHT DOMAINS, BY WEIGHT", 14.5, ORANGE, bold=True, anchor=MSO_ANCHOR.MIDDLE)
ALLW = {1: ("Agents and Workflows", 14.7), 2: ("Applications and Integration", 33.1), 3: ("Claude Code", 3.1), 4: ("Eval, Testing, and Debugging", 2.6),
        5: ("Model Selection and Optimization", 16.8), 6: ("Prompt and Context Engineering", 11.0), 7: ("Security and Safety", 8.1), 8: ("Tools and MCPs", 10.6)}
for d in range(1, 9):
    yy = y0 + 0.42 + (d - 1) * 0.58; nm, wt = ALLW[d]
    bw = max(0.12, (w - 2.15) * wt / 33.1)
    rect(s, x, yy + 0.08, bw, 0.38, DC[d])
    tb(s, x + bw + 0.1, yy, w - bw - 0.1, 0.54, f"**D{d} {wt}%**  {nm}", 13.5, INK, anchor=MSO_ANCHOR.MIDDLE, min_size=12.5)
s = page("CCDV-F · WHERE THE POINTS ARE", "A third of the exam is one domain", "And a fifth of it is general software engineering that never mentions Claude.",
         notes="From the wiki's Reading the Blueprint page, worked out by arithmetic from guide section 6. The eight heaviest skills: Claude Application Design 8.6, Software Engineering Foundations 7.4, Claude API Mechanics 6.8, Technical Fundamentals 6.1, Agent Construction 5.3, LLM Fundamentals 5.2, Agent Patterns 4.9, Prompt Engineering 4.6 = 48.9%. General engineering: Software Engineering Foundations 7.4 + Technical Fundamentals 6.1 + Understanding Requirements 3.4 + Systems Life Cycle 2.8 = 19.7%.\n\nLearners from a non-developer background: that 19.7% is your biggest gap, and Claude documentation won't close it.")
bignum(s, L, BT + 0.05, 3.95, 2.35, "33.1%", "Domain 2, Applications and Integration", TEAL)
bignum(s, L + 4.15, BT + 0.05, 3.95, 2.35, "48.9%", "carried by the 8 heaviest of the 25 skills", ORANGE)
bignum(s, L + 8.3, BT + 0.05, 3.95, 2.35, "19.7%", "general engineering: REST, JSON, async, git, life cycle", VIOLET)
matrix(s, ["Heaviest skills", "Weight", "Topic"], [["Claude Application Design", "8.6%", "Topic 2"], ["Software Engineering Foundations", "7.4%", "Topic 2"],
       ["Claude API Mechanics", "6.8%", "Topic 2"], ["Technical Fundamentals", "6.1%", "Topic 5"]], [6.5, 2.5, 3.25], y=BT + 2.65, size=15.5, hh=0.42)
s = page("CCDV-F · ONE MECHANISM, SEVERAL DOMAINS", "Learn it once, score it three times", "Low domain weights understate a mechanism that the blueprint lists under several headings.",
         notes="From the wiki's Reading the Blueprint, section 2. Claude Code is only 3.1% as a domain, but CLAUDE.md and settings.json also sit in Configuration Management (D2), hooks in Agent Construction (D1) and Claude Hooks (D7).")
matrix(s, ["Mechanism", "Where the blueprint lists it", "Taught in"], [
    ["Hooks", "Agent Construction (D1), Claude Hooks (D7), Guardrails (D7)", "Labs 1.5, 7.3"],
    ["CLAUDE.md and settings.json", "Configuration Management (D2), Claude Code Operation (D3)", "Lab 3.1"],
    ["Prompt caching", "Claude API Mechanics (D2), Cost and Token Management (D5)", "Lab 5.5"],
    ["Subagents and context isolation", "Agent Architecture and Patterns (D1), Context Engineering (D6)", "Labs 1.6, 6.2"],
    ["Tool schemas", "API Mechanics, Application Design (D2), Tools (D8), Output Handling (D6)", "Labs 6.5, 8.1"],
    ["Untrusted input", "Prompt Engineering (D6), AI Application Security (D7)", "Labs 2.8, 7.1"]], [3.3, 6.6, 2.35], size=15)
s = page("CCDV-F · BEFORE YOU BOOK", "The exam changes on 7 December 2026", "This course follows exam guide v1.0. Check the updated guide before you prepare for a later date.", RED,
         notes="Anthropic's Partner Academy says the Developer – Foundations exam gets updated content from 7 December 2026, with updated guides available from 17 November 2026 (checked 6 November 2026). If a learner tests on or after 7 December, they should compare the new blueprint's weights and skills with this course's eight topics.\n\nWhere guide v1.0 and the live docs differ: on API version 2026-10-21, temperature, top_p and top_k return a 400; budget_tokens is replaced by adaptive thinking and effort; custom commands have merged into skills; forced tool_choice returns a 400 on Opus 5.5, Sonnet 5.5 and Fable 5.x. Know both the older pattern and the current one.")
tiles(s, [("Updated guide: 17 Nov 2026", "Compare its domains and weights with this course's eight topics.", RED),
          ("Retakes", "Wait 14, then 30, then 90 days. Up to four attempts in a rolling 12 months.", ORANGE),
          ("Renewal", "Valid 12 months. On-time renewal is a free, non-proctored assessment.", TEAL),
          ("Guide vs live docs", "Some v1.0 wording predates current API behaviour. Know both, answer the question asked.", VIOLET)], cols=2, size=17.5, hsize=16.5)

# ---------------------------------------------------------------- 15-17 the labs
s = page("HOW THE PRACTICE WORKS", f"One support desk, {len(LABS)} labs, every skill", "Kestrel Outfitters sells outdoor gear. Its support desk grows from one API call to a secured, budgeted, tool-using system.",
         notes="Every lab uses the same fictional company and data in labs/data: five customers, eight orders, twelve tickets and a seven-rule support policy. Ticket T-204 carries a hidden prompt injection; T-205 carries personal data; T-206 asks for a refund above the agent's limit.")
f = Flow(s, cols=4, rows=1, area=(L, BT - 0.05, R, BT + 0.95), nw=2.75, nh=0.95)
for i, (t, k) in enumerate((("Kestrel tickets and orders", "start"), ("A curl or Python script calls Claude", "proc"), ("Read the output, change one thing", "dec"), ("Exam angle", "ok"))): f.node(f"n{i}", k, t, i, 0, size=17)
for i in range(3): f.edge(f"n{i}", f"n{i+1}", color=GREY)
cnt = {d.DOMAIN: len(d.LABS) for d in DOMS}
def lab_range(ls):
    return f"{ls[0]['id']} to {ls[-1]['id']}  ({len(ls)} labs)" if len(ls) > 1 else f"{ls[0]['id']}  (1 lab)"
rows = [[f"Topic {d.DOMAIN}", d.NAME, f"{d.WEIGHT}%", lab_range([l for l in LABS if l["domain"] == d.DOMAIN])] for d in DOMS]
matrix(s, ["Topic", "Exam domain", "Weight", "Labs"], rows, [1.5, 5.4, 1.5, 3.85], y=BT + 1.15, size=14, hh=0.4, min_size=12.5)
s = page("SETUP", "One environment, one key, then every lab runs", "uv builds the Python environment from requirements.txt. Your API key lives in labs/.env, never in code.", TEAL,
         notes="Install uv (https://docs.astral.sh/uv/). In the labs folder: uv venv creates .venv with Python 3.12; activate it; uv pip install -r requirements.txt installs the pinned anthropic SDK, the Claude Agent SDK, the MCP SDK and python-dotenv. Copy .env.example to .env and paste a Claude Console API key after ANTHROPIC_API_KEY=. The key is billed to the Console workspace; a claude.ai Pro or Max plan does not include API usage. Give the key an expiry and put the workspace on a spend limit.\n\n.env and .venv are git-ignored. Python scripts load the key with python-dotenv; the curl scripts source labs/env.sh, which reads the same file.\n\nWindows: activate with .venv\\Scripts\\Activate.ps1 and run the .sh scripts in Git Bash or WSL.\n\nThe set-up mirrors Lesson 0.3 (the developer workbench) of Superposition's 12-hour CCDV-F course on YouTube, which the lab progression follows. Research only: learners get the labs, not the video.")
code(s, L, BT + 0.02, 7.5, 3.1, "cd labs\nuv venv --python 3.12\nsource .venv/bin/activate\nuv pip install -r requirements.txt\ncp .env.example .env   # paste your key", 16, "Once, from the course folder")
x = L + 7.65; w = R - x
card(s, x, BT + 0.02, w, 1.47, "One model", "Every lab calls `claude-haiku-5-5`: $0.10 / $0.50 per million tokens.", TEAL, size=16)
card(s, x, BT + 1.63, w, 1.49, "No key in code", "Scripts read ANTHROPIC_API_KEY from labs/.env, which Git ignores.", RED, size=16)
card(s, L, BT + 3.3, R - L, BB - BT - 3.3, "Claude Agent SDK and Claude Code", "requirements.txt installs the Agent SDK, which brings its own Claude Code engine. Topics 3 and 7 also use the claude command in a terminal.", GOLD, size=17)
s = page("HOW EACH LAB RUNS", "Pick an answer, see why, then watch it work", "The exam tests judgement. Each lab gives you a call to make, the reason, and the evidence.", ORANGE)
f = Flow(s, cols=5, rows=1, area=(L, BT + 0.1, R, BT + 2.1), nw=2.0, nh=1.7)
for i, (t, k) in enumerate((("Read the question", "start"), ("Pick an answer", "dec"), ("Run the script: curl or Python", "proc"), ("Read the output and the answer", "dark"), ("Change one thing and rerun", "ok"))): f.node(f"n{i}", k, t, i, 0, size=17)
for i in range(4): f.edge(f"n{i}", f"n{i+1}", color=GREY)
card(s, L, BT + 2.4, 6.05, BB - BT - 2.4, "How to read a lab slide", "Red: the tempting design. Teal: the answer. Gold: what you should see. The code panel shows the commands to run in the lab's folder.", RED, size=17)
card(s, L + 6.2, BT + 2.4, 6.05, BB - BT - 2.4, "Where the questions come from", "Written for this course from the exam guide's skill statements, in the guide's item style. Speaker notes explain every wrong option.", TEAL, size=17)

# ---------------------------------------------------------------- topics
for d in DOMS:
    col = DC[d.DOMAIN]
    mine = [l for l in LABS if l["domain"] == d.DOMAIN]
    SMAP["topic"][d.DOMAIN] = [here() + 1, None]
    divider(f"T{d.DOMAIN}", f"TOPIC {d.DOMAIN}  ·  EXAM DOMAIN {d.DOMAIN}  ·  {d.WEIGHT}% OF THE EXAM", d.NAME, d.SUB, col,
            notes=f"Learning outcome LO{d.DOMAIN}: {d.LO}\n\n{d.FOCUS}")
    s = page(f"TOPIC {d.DOMAIN} MAP", f"{len(d.SKILLS)} skill{'s' if len(d.SKILLS) > 1 else ''}, {len(mine)} lab{'s' if len(mine) > 1 else ''}", "Concept first, then its labs, straight away.", col,
             notes="\n\n".join(f"Skill {k} {v['name']} ({v['weight']}%). Exam guide: {v['guide']}" for k, v in d.SKILLS.items()))
    rows = []
    for k, v in d.SKILLS.items():
        ls = [l for l in mine if l["skill"] == k]
        rows.append([f"{k}  {v['name']}", f"{v['weight']}%", ", ".join(str(l["id"]) for l in ls if l["core"]) or "–", ", ".join(str(l["id"]) for l in ls if not l["core"]) or "–"])
    matrix(s, ["Skill", "Weight", "Labs in class", "Self-practice"], rows, [6.0, 1.6, 2.4, 2.25], size=16, hh=0.46)
    for k, v in d.SKILLS.items():
        SMAP["skill"][k] = [here() + 1, None]
        kick = f"SKILL {k}  ·  {v['name'].upper()}  ·  {v['weight']}% OF THE EXAM"
        for sp in v["slides"]:
            render(sp, col, kick)
        for l in mine:
            if l["skill"] == k:
                lab_question(l, col); lab_slide(l, col); SMAP["lab"][l["id"]] = [here() - 1, here()]
        SMAP["skill"][k][1] = here()
    s = page(f"TOPIC {d.DOMAIN} RECAP  ·  LO{d.DOMAIN}  ·  BEST ANSWER VS TEMPTING ANSWER", f"{d.NAME}: what the exam rewards", "Situations from this topic, the right call, and the distractor written to look like it.", col, notes=f"Recap for learning outcome LO{d.DOMAIN}: {d.LO}\n\nCover the two right-hand columns and ask the room for the best answer to each situation.")
    matrix(s, ["The situation", "✓ Best answer", "✗ Tempting, and wrong"], [list(r) for r in d.RECAP], [3.9, 4.2, 4.15], size=15.5, hh=0.46,
           cols=[DARK, TEAL, RED])
    SMAP["topic"][d.DOMAIN][1] = here()

# ---------------------------------------------------------------- close
SMAP["named"]["close"] = here() + 1
s = page("WHAT YOU ACHIEVED", "You built the support desk the exam asks about", "Eight domains, each one proved in a lab rather than recited.")
tiles(s, [(f"D{d.DOMAIN}  {d.NAME}", d.LO.split(",")[0] + ".", DC[d.DOMAIN]) for d in DOMS], cols=2, size=14.5, hsize=14.5)
s = page("WHAT COMES NEXT", "Four weeks from this classroom to the exam", "Weight order, with one app growing as you go. The guide's only hands-on advice: build and operate one.", TEAL,
         notes="The four-week plan from the wiki's CCDV-F home page. Week 1: Domain 2 (API mechanics, streaming, batch, application design, configuration); build a small app with streaming and a batch job. Week 2: Domains 1 and 8; add a tool loop, then the same tool as an MCP server. Week 3: Domains 5 and 6; add caching, log usage, compare two models and effort levels, validate output. Week 4: Domains 7, 3, 4 and the software engineering gaps; add a hook and permissions, try injecting your own app, read a trace. Then the practice exam, and revisit what you missed.")
chevrons(s, ["Week 1: Domain 2. Streaming and a batch job", "Week 2: Domains 1 and 8. A tool loop, then an MCP server", "Week 3: Domains 5 and 6. Caching, usage logs, validation", "Week 4: Domains 7, 3, 4. A hook, an injection test, a trace"], y=BT + 0.45, h=2.7, size=18)
card(s, L, BT + 3.6, R - L, BB - BT - 3.6, "Then", "Sit the practice exam timed, rerun the lab behind every miss, and re-check the blueprint if you test on or after 7 December 2026.", RED, size=18)
s = page("TEST YOURSELF  ·  HOW TO THINK ON EXAM DAY", "Name the constraint, then pick the smallest fix that meets it", "The three official sample answers all follow these four rules.", RED,
         notes="Sample 1 (batch): the constraint is cost with an overnight deadline, so the Message Batches API wins; parallel synchronous calls, lower max_tokens or a smaller model don't address batch versus realtime. Sample 2 (injection): treat retrieved content as untrusted, separate it from instructions and gate sensitive actions; temperature, a polite request or a bigger model don't. Sample 3 (MCP): reuse across apps and independent maintenance means an MCP server.\n\nThe long-form reference course by Vivek Amilkanthawar (YouTube, 'Claude Certified Developer (CCDV-F): The Full Exam Prep Course, All 17 Lessons') frames every item as one of four decisions: what runs, how it calls Claude, what Claude sees and says, and whether it survives production. Research only: learners get the official guide and this course's labs.")
tiles(s, [("1 · Find the stated constraint", "Cost, latency, reuse, audit, data residency. The right option answers that one.", ORANGE),
          ("2 · Enforce in code, don't ask in a prompt", "Money, deletion and data leaving the system need a hook, gate or permission.", TEAL),
          ("3 · Untrusted text is data, never instructions", "Tickets, web pages and tool output can't trigger sensitive actions.", VIOLET),
          ("4 · Prefer the simplest design that works", "A workflow before an agent; one call before a workflow; the API before a framework.", GOLD)], cols=2, size=17.5, hsize=16.5)
s = page("BEFORE YOU LEAVE", "Take the course with you", "Everything you used today is in the course repository and on the course page.", TEAL)
chevrons(s, ["Download the slides, Learner Guide and labs", "Run every self-practice lab you skipped", "Sit the practice exam", "Book CCDV-F through the Partner Academy"], y=BT + 0.5, h=3.9, size=21)
s = page("TEST YOURSELF", "Practice Exam", "Your last step: 53 items, 120 minutes, scored by domain. Then rerun the lab behind anything you missed.", VIOLET)
rect(s, L, BT + 0.1, R - L, 1.1, WHITE, VIOLET, MSO_SHAPE.RECTANGLE, 1.5)
t_ = tb(s, L + 0.3, BT + 0.1, R - L - 0.6, 1.1, CO.PRACTICE_URL, 19, VIOLET, "Calibri", True, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE, min_size=14)
t_.text_frame.paragraphs[0].runs[0].hyperlink.address = CO.PRACTICE_URL
chevrons(s, ["Sit it under timed conditions: 53 items, 120 minutes", "Read every explanation, right and wrong", "Find the lab for each miss (Lab 1.1 to 8.5)", "Retake it until you clear 80%"], y=BT + 1.75, h=3.1, size=20, cols=[VIOLET, TEAL, ORANGE, RED])
s = new(DARK); hero(s)
tb(s, 0.9, 2.1, 9, 1.3, "Thank You", 66, WHITE, "Cambria", True)
tb(s, 0.9, 3.5, 9, 1.1, "Build it, break it on purpose, and keep the evidence.", 24, C("E6E2D8"))
tb(s, 0.9, 5.4, 8.5, 0.8, f"{CO.ORG}\nUEN: {CO.UEN}", 20, WHITE, bold=True)
footer(s, dark=True)

# ---------------------------------------------------------------- transitions: fade everywhere, push on dividers (before p:timing)
P = "http://schemas.openxmlformats.org/presentationml/2006/main"
for i, sl in enumerate(p.slides, 1):
    tr = etree.Element(f"{{{P}}}transition"); tr.set("spd", "fast" if i not in DIVIDERS else "med")
    etree.SubElement(tr, f"{{{P}}}{'push' if i in DIVIDERS else 'fade'}")
    tm = sl._element.find(f"{{{P}}}timing")
    if tm is not None: tm.addprevious(tr)
    else:
        cm = sl._element.find(f"{{{P}}}clrMapOvr")
        (cm.addnext(tr) if cm is not None else sl._element.append(tr))
p.core_properties.title = f"{CO.TITLE} Trainer Slides v{CO.DECK_VERSION}"; p.core_properties.author = CO.ORG
os.makedirs(os.path.dirname(OUT), exist_ok=True)
p.save(OUT)
SMAP["named"]["total"] = len(p.slides)
if not os.environ.get("CCDVF_DOMAINS"):   # a one-domain test build must not overwrite the full map
    import json as _j; _j.dump(SMAP, open(os.path.join(os.path.dirname(HERE), "slide_map.json"), "w"), indent=1)
print("slides", len(p.slides), "->", OUT)
print("PROBLEMS", len(D.PROBLEMS)); print("\n".join(D.PROBLEMS))
