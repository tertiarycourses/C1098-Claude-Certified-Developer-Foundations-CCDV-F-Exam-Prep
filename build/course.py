"""Course metadata: the single source for the deck, Lesson Plan, Learner Guide and README."""
import importlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

TITLE = "Claude Certified Developer - Foundations (CCDV-F) Exam Prep"
SHORT = "Claude Certified Developer – Foundations"
FILE_STEM = "Claude-Certified-Developer-Foundations"
CODE = "C1098"
VERSION = "1.0"
DATE = "13 November 2026"
DURATION = "2 days / 15 hours (9:30am – 5:30pm daily, 30-minute lunch)"
TRAINER = "Dr Alfred Ang"
ORG = "Tertiary Infotech Academy Pte Ltd"
UEN = "201200696W"
REPO = "https://github.com/tertiarycourses/C1098-Claude-Certified-Developer-Foundations-CCDV-F-Exam-Prep"
COURSE_PAGE = "https://www.tertiarycourses.com.sg/claude-certified-developer-foundations-ccdv-f-exam-prep.html"
PRACTICE_URL = "https://exams.tertiaryinfotech.com/practice-exams/anthropic/anthropic-ccdv-foundations"
GUIDE_URL = "https://anthropic-partners.skilljar.com/claude-certified-developer-foundations-certification"

DECK = f"{CODE}-{FILE_STEM}-Trainer-Slides-v{VERSION}"
LP = f"LP-{FILE_STEM}-v{VERSION}"
LG = f"LG-{FILE_STEM}-v{VERSION}"

VERSIONS = [("1.0", DATE, "Initial release. Course rebuilt for the Claude Certified Developer – Foundations (CCDV-F) exam guide v1.0: "
             "eight topics, one per exam domain, 25 weighted skills, and hands-on labs on the Kestrel Outfitters support desk. "
             "Replaces the earlier C1098 Google Cloud Associate Cloud Engineer material, which is archived.", ORG)]

# Exam guide v1.0, section 5 (effective July 2026).
EXAM = [("Credential", "Claude Certified Developer – Foundations (CCDV-F)"),
        ("Items", "53, multiple-choice and multiple-response"),
        ("Time limit", "120 minutes"),
        ("Passing score", "Scaled 720 on 100–1,000"),
        ("Delivery", "Pearson VUE: online proctored or test center"),
        ("Exam fee", "$125 USD per attempt"),
        ("Validity", "12 months; free on-time renewal assessment"),
        ("Retakes", "Wait 14, 30, then 90 days; up to 4 a year"),
        ("Results", "Pass/fail, scaled score, % correct by domain")]


def domains():
    """Every content/dN.py that exists, in domain order."""
    out = []
    only = os.environ.get("CCDVF_DOMAINS")   # e.g. "2" or "4,5": build only these (for testing one domain)
    for i in range(1, 9):
        if only and str(i) not in only.split(","):
            continue
        if os.path.exists(os.path.join(HERE, "content", f"d{i}.py")):
            out.append(importlib.import_module(f"content.d{i}"))
    return out


def labs():
    """All labs in id order, each with its domain number and folder name."""
    ls = []
    for d in domains():
        for l in d.LABS:
            ls.append(dict(l, domain=d.DOMAIN, folder=f"lab-{l['id']:02d}-{l['slug']}"))
    return sorted(ls, key=lambda l: l["id"])


# The timetable. A block names the domain and the skills it covers; the labs follow from the content files.
B = lambda start, end, kind, name, domain=None, skills=None, note="": dict(start=start, end=end, kind=kind, name=name, domain=domain, skills=skills, note=note)
DAY1 = [B("09:30", "10:00", "admin", "Welcome, the CCDV-F exam, how the labs work, setup check", note="Show where the course material is. Every learner runs Lab 02 with --offline before 10:00."),
        B("10:00", "11:45", "topic", "Topic 1: Agents and Workflows", 1, ["1.1", "1.2", "1.3"]),
        B("11:45", "12:30", "topic", "Topic 2: Applications and Integration", 2, ["2.1", "2.2"]),
        B("12:30", "13:00", "lunch", "Lunch"),
        B("13:00", "16:00", "topic", "Topic 2, continued", 2, ["2.3", "2.4", "2.5", "2.6"]),
        B("16:00", "16:45", "topic", "Topic 3: Claude Code", 3, ["3.1"]),
        B("16:45", "17:30", "topic", "Topic 4: Eval, Testing, and Debugging", 4, ["4.1"])]
DAY2 = [B("09:30", "11:45", "topic", "Topic 5: Model Selection and Optimization", 5, ["5.1", "5.2", "5.3", "5.4"]),
        B("11:45", "12:30", "topic", "Topic 6: Prompt and Context Engineering", 6, ["6.1"]),
        B("12:30", "13:00", "lunch", "Lunch"),
        B("13:00", "13:45", "topic", "Topic 6, continued", 6, ["6.2", "6.3"]),
        B("13:45", "15:00", "topic", "Topic 7: Security and Safety", 7, ["7.1", "7.2", "7.3", "7.4"]),
        B("15:00", "16:30", "topic", "Topic 8: Tools and MCPs", 8, ["8.1", "8.2", "8.3"]),
        B("16:30", "17:30", "recap", "Exam strategy, practice exam and wrap-up", note="Learners start the practice exam timed and finish it after class.")]


def mins(b):
    f = lambda t: int(t[:2]) * 60 + int(t[3:])
    return f(b["end"]) - f(b["start"])


def block_labs(b, core=True):
    if not b["skills"]:
        return []
    return [l for l in labs() if l["skill"] in b["skills"] and (l["core"] if core else True)]


def lab_ids(ls):
    ids = [str(l["id"]) for l in ls]
    return ("Labs " if len(ids) > 1 else "Lab ") + ", ".join(ids) if ids else ""
