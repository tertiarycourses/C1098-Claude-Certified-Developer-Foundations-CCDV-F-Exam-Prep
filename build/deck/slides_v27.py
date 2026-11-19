"""v2.7 slide bodies, shared by build_deck.py and edit_deck_v2.7.py.

- trainer_general / trainer_alfred: the About the Trainer layout copied from
  TGS-2025052468 Agentic AI Applications with Claude Code (v26 deck, slides 3 and 4):
  dark profile card with avatar, name and role; icon rows on the right, scaled up to the deck's 19 pt body size.
- exam_body: the official "Exam Details at a Glance" table plus the domain weights.
- LOS: one-sentence learning outcomes summarised from each domain's task statements.
- SCENARIO_DOMAINS: primary domains per exam scenario, from the exam guide.
"""
import os
from pptx.util import Inches, Pt
from pptx.oxml.ns import qn
from lxml import etree
from deck_lib import *

ART = os.path.join(os.path.dirname(os.path.abspath(__file__)), "trainer")
ROLE = C("E89877")   # light orange that reads on the dark card

DOMAINS = {1: "Agentic Architecture & Orchestration", 2: "Tool Design & MCP Integration", 3: "Claude Code Configuration & Workflows",
           4: "Prompt Engineering & Structured Output", 5: "Context Management & Reliability"}
WEIGHT = {1: 27, 2: 18, 3: 20, 4: 20, 5: 15}

# Exam guide, section 6: one line per domain, drawn from its task statements.
LOS = ["Design agentic loops and coordinator-subagent systems with hooks, enforced handoffs and resumable sessions.",
       "Build clear tool interfaces and MCP integrations that return structured errors and give each agent only the tools it needs.",
       "Configure Claude Code with CLAUDE.md, skills, path rules and plan mode, then run it in your CI/CD pipeline.",
       "Get consistent, schema-valid output with explicit criteria, few-shot examples, retry loops, batching and multi-pass review.",
       "Keep context, errors and provenance intact across long multi-agent runs, and escalate to a human when confidence is low."]

# Exam guide, section 2: primary domains per scenario.
SCENARIO_DOMAINS = {1: [1, 2, 5], 2: [3, 5], 3: [1, 2, 5], 4: [1, 2, 3], 5: [3, 4], 6: [4, 5]}

# Exam guide, section 3 (printed 8 Jul 2026). Response format and result reporting follow
# this later revision; an earlier copy read "one correct answer and three incorrect options"
# and "Pass or fail".
EXAM = [("Credential", "Claude Certified Architect – Foundations (CCAR-F)"),
        ("Number of questions", "60"),
        ("Time limit", "120 minutes"),
        ("Response format", "Multiple choice and multiple response; each item says how many"),
        ("Exam structure", "4 scenarios drawn from a bank of 6"),
        ("Content domains", "5, weighted as shown on the right"),
        ("Delivery", "Online proctored or at a test center"),
        ("Exam fee", "$125 USD"),
        ("Scoring", "Scaled score of 100–1,000; minimum passing score 720"),
        ("Validity period", "12 months from the date the credential is awarded"),
        ("Result reporting", "Pass or fail, with scaled score and percent-correct by domain")]


def _shadow(sh):
    sp = sh._element.spPr
    for e in sp.findall(qn("a:effectLst")): sp.remove(e)
    eff = etree.SubElement(sp, qn("a:effectLst"))
    o = etree.SubElement(eff, qn("a:outerShdw"), blurRad="101600", dist="38100", dir="5400000", algn="bl", rotWithShape="0")
    c = etree.SubElement(o, qn("a:srgbClr"), val="000000"); etree.SubElement(c, qn("a:alpha"), val="16000")

def _icon(s, x, y, d, img, fill, pad):
    rect(s, x, y, d, d, fill, None, MSO_SHAPE.OVAL)
    s.shapes.add_picture(os.path.join(ART, img), Inches(x + pad), Inches(y + pad), Inches(d - 2 * pad), Inches(d - 2 * pad))

BODY = 19   # body size of the concept slides (e.g. slide 26), which the user set as the house size

def _card(s, name, role, nsize):
    x0, y0, w, h = L, 1.75, 3.9, 4.95
    _shadow(rect(s, x0, y0, w, h, DARK, None, MSO_SHAPE.ROUNDED_RECTANGLE, adj=0.03, name="trainer card"))
    _icon(s, x0 + (w - 0.95) / 2, y0 + 0.45, 0.95, "person.png", ORANGE, 0.23)
    tb(s, x0 + 0.1, y0 + 1.6, w - 0.2, 0.65, name, nsize, WHITE, "Cambria", True, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE, min_size=20, name="trainer name")
    tb(s, x0 + 0.1, y0 + 2.28, w - 0.2, 0.45, role, 16, ROLE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, name="trainer role")
    return x0, y0, w

def _row(s, x, y, img, text, size=BODY, fill=TEAL, w=None, link=None, h=1.0):
    d = 0.68; w = w or R - (x + d + 0.22)
    _icon(s, x, y, d, img, fill, 0.17)
    t = tb(s, x + d + 0.22, y + d / 2 - h / 2, w, h, text, size, INK, anchor=MSO_ANCHOR.MIDDLE, min_size=17)
    if link:
        r = t.text_frame.paragraphs[0].runs[0]; r.hyperlink.address = link; r.font.underline = True
        # keep the run colour (ink) instead of the theme's blue hyperlink colour, as in the reference deck
        hl = r._r.rPr.find(qn("a:hlinkClick")); ext = etree.SubElement(etree.SubElement(hl, qn("a:extLst")), qn("a:ext"), uri="{A12FA001-AC4F-418D-AE19-62706E023703}")
        etree.SubElement(ext, "{http://schemas.microsoft.com/office/drawing/2018/hyperlinkcolor}hlinkClr", val="tx")
    return t

def trainer_general(s):
    _card(s, "[ Trainer Name ]", "[ Title / Role ]", 24)
    x = L + 4.25
    for i, (img, lab, line) in enumerate([("qualifications.png", "Qualifications", 34), ("expertise.png", "Expertise", 38),
                                          ("experience.png", "Experience", 37), ("link.png", "Contact / Profile", 32)]):
        _row(s, x, 1.95 + i * 1.2, img, f"{lab}:  " + "_" * line)

def trainer_alfred(s):
    """Dr Alfred Ang's profile, as in the reference deck TGS-2025052468 Agentic AI Applications with Claude Code v27 (slide 4)."""
    x0, y0, w = _card(s, "Dr. Alfred Ang", "AI Trainer & Engineer", 26)
    BADGES = (("badge-claude-certified-architect-foundations.png", "Badge Claude Certified Architect Foundations"),
              ("badge-claude-certified-developer-foundations.png", "Badge Claude Certified Developer Foundations"),
              ("badge-claude-certified-associate.png", "Badge Claude Certified Associate"))
    b = 1.16; gap = 0.1; bx = x0 + (w - len(BADGES) * b - (len(BADGES) - 1) * gap) / 2
    for k, (img, nm) in enumerate(BADGES):
        s.shapes.add_picture(os.path.join(ART, img), Inches(bx + k * (b + gap)), Inches(y0 + 3.25), Inches(b), Inches(b)).name = nm
    x = L + 4.25
    rows = [("qualifications.png", "PhD-qualified trainer specialising in AI, software engineering and developer tooling."),
            ("expertise.png", "Hands-on experience building agentic AI applications with Claude Code."),
            ("experience.png", "Trains professionals across Singapore on practical, project-based AI skills."),
            ("certifications.png", "Claude Certified Architect, Developer and Associate (CCAR-F, CCDV-F, CCAO-F); also PMP, AWS, Microsoft, CompTIA, CKA, CKAD.")]
    for i, (img, t) in enumerate(rows): _row(s, x, 1.75 + i * 1.0, img, t, h=1.05 if i == 3 else 1.0)
    _row(s, x, 5.92, "linkedin.png", "linkedin.com/in/angchewhoe", fill=ORANGE, w=3.4, link="https://www.linkedin.com/in/angchewhoe", h=0.6)
    _row(s, x + 4.35, 5.92, "github.png", "github.com/alfredang", fill=ORANGE, w=2.9, link="https://github.com/alfredang", h=0.6)

def exam_body(s, size=15):
    """Left: the guide's fact table. Right: the five domain weights. One text size for the whole page, never shrunk."""
    y0, rh, lw, vw = 1.82, 0.46, 2.0, 5.9
    for i, (k, v) in enumerate(EXAM):
        y = y0 + i * rh
        rect(s, L, y, lw + vw, 0.012, LINE, name="rule")
        tb(s, L, y, lw - 0.1, rh, k, size, GREY, anchor=MSO_ANCHOR.MIDDLE, min_size=size)
        tb(s, L + lw, y, vw, rh, v, size, INK, anchor=MSO_ANCHOR.MIDDLE, min_size=size, bold=v in ("60", "120 minutes"))
    rect(s, L, y0 + len(EXAM) * rh, lw + vw, 0.012, LINE, name="rule")
    x = L + lw + vw + 0.35; w = R - x
    tb(s, x, y0, w, rh, "FIVE CONTENT DOMAINS, BY WEIGHT", size, ORANGE, bold=True, anchor=MSO_ANCHOR.MIDDLE, min_size=size)
    for d in range(1, 6):
        y = y0 + rh + 0.06 + (d - 1) * 0.92
        tb(s, x, y, w, 0.36, DOMAINS[d], size, INK, anchor=MSO_ANCHOR.MIDDLE, min_size=size)
        box(s, x, y + 0.38, w * WEIGHT[d] / 27, 0.4, f"Domain {d}  ·  {WEIGHT[d]}%", DOM[d], WHITE, size, None, True, shape=MSO_SHAPE.RECTANGLE, inset=0.08, align=PP_ALIGN.LEFT, min_size=size)

def scenario_domains_text(n):
    return "\n".join(f"**Domain {d}**  ·  {DOMAINS[d]}" for d in SCENARIO_DOMAINS[n])
