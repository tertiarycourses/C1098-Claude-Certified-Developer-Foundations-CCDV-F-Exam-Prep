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
VERSION = "1.3"           # deck, LP and LG move together: the LP and LG cite the deck version
DECK_VERSION = VERSION
DECK_DATE = "26 November 2026"
DATE = "26 November 2026"
DATE_V12 = "19 November 2026"
DATE_V11 = "13 November 2026"
DURATION = "2 days / 15 hours (9:30am – 5:30pm daily, 30-minute lunch)"
TRAINER = "Dr Alfred Ang"
ORG = "Tertiary Infotech Academy Pte Ltd"
UEN = "201200696W"
REPO = "https://github.com/tertiarycourses/C1098-Claude-Certified-Developer-Foundations-CCDV-F-Exam-Prep"
COURSE_PAGE = "https://www.tertiarycourses.com.sg/claude-certified-developer-foundations-ccdv-f-exam-prep.html"
PRACTICE_URL = "https://exams.tertiaryinfotech.com/practice-exams/anthropic/anthropic-ccdv-foundations"
GUIDE_URL = "https://anthropic-partners.skilljar.com/claude-certified-developer-foundations-certification"

DECK = f"{CODE}-{FILE_STEM}-Trainer-Slides-v{DECK_VERSION}"
LP = f"LP-{FILE_STEM}-v{VERSION}"
LG = f"LG-{FILE_STEM}-v{VERSION}"

VERSIONS = [("1.0", DATE_V11, "Initial release. Course rebuilt for the Claude Certified Developer – Foundations (CCDV-F) exam guide v1.0: "
             "eight topics, one per exam domain, 25 weighted skills, and hands-on labs on the Kestrel Outfitters support desk. "
             "Replaces the earlier C1098 Google Cloud Associate Cloud Engineer material, which is archived.", ORG),
            ("1.1", DATE_V11, "Labs rebuilt and organised by exam domain (Lab 1.1 to Lab 8.5, one folder per domain): each domain starts from a simple "
             "API call and builds up to its tasks, with curl and Python scripts, a shared uv environment (requirements.txt, Claude Agent SDK, MCP SDK) "
             "and step-by-step READMEs. Every lab uses Claude Haiku 5.5 and reads the API key from labs/.env. Lab 8.3 builds an MCP server. "
             "Deck, Lesson Plan and Learner Guide updated to match.", ORG),
            ("1.2", DATE_V12, "Trainer slide: Dr Alfred Ang is a Claude Certified Architect, Developer and Associate (CCAR-F, CCDV-F, CCAO-F), "
             "with the three badges. Lesson Plan and Learner Guide cite trainer deck v1.2; content otherwise unchanged.", ORG),
            ("1.3", DATE, "Trainer slide: Dr Alfred Ang is a Claude Certified Architect and Claude Certified Developer (CCAR-P, CCAR-F, CCDV-F), "
             "adding the Claude Certified Architect - Professional (CCAR-P) badge (four badges). Lesson Plan and Learner Guide cite trainer deck v1.3; content otherwise unchanged.", ORG)]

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


def slug(s):
    return "-".join("".join(c if c.isalnum() else " " for c in s.lower()).split())


def domain_folder(d):
    return f"domain-{d.DOMAIN}-{slug(d.NAME)}"


def labs():
    """All labs in course order. A lab's id is "<domain>.<n>" (Lab 1.1, 1.2 ... 8.5); its folder is
    labs/domain-<D>-<name>/lab-<n>-<slug>/."""
    ls = []
    for d in domains():
        for l in d.LABS:
            ls.append(dict(l, domain=d.DOMAIN, id=f"{d.DOMAIN}.{l['n']}", folder=f"{domain_folder(d)}/lab-{l['n']}-{l['slug']}"))
    return sorted(ls, key=lambda l: (l["domain"], l["n"]))


# The timetable. A block names the domain and the skills it covers; the labs follow from the content files.
B = lambda start, end, kind, name, domain=None, skills=None, note="": dict(start=start, end=end, kind=kind, name=name, domain=domain, skills=skills, note=note)
DAY1 = [B("09:30", "10:00", "admin", "Welcome, the CCDV-F exam, how the labs work, setup check", note="Show where the course material is. Every learner sets up the uv environment and labs/.env, then runs Lab 1.1 before 10:00."),
        B("10:00", "11:45", "topic", "Topic 1: Agents and Workflows", 1, ["1.1", "1.2", "1.3"]),
        B("11:45", "12:30", "topic", "Topic 2: Applications and Integration", 2, ["2.1", "2.2"]),
        B("12:30", "13:00", "lunch", "Lunch"),
        B("13:00", "16:00", "topic", "Topic 2, continued", 2, ["2.3", "2.4", "2.5", "2.6"]),
        B("16:00", "16:45", "topic", "Topic 3: Claude Code", 3, ["3.1"]),
        B("16:45", "17:30", "topic", "Topic 4: Eval, Testing, and Debugging", 4, ["4.1"])]
DAY2 = [B("09:30", "11:30", "topic", "Topic 5: Model Selection and Optimization", 5, ["5.1", "5.2", "5.3", "5.4"]),
        B("11:30", "12:30", "topic", "Topic 6: Prompt and Context Engineering", 6, ["6.1", "6.2"]),
        B("12:30", "13:00", "lunch", "Lunch"),
        B("13:00", "13:30", "topic", "Topic 6, continued", 6, ["6.3"]),
        B("13:30", "14:45", "topic", "Topic 7: Security and Safety", 7, ["7.1", "7.2", "7.3", "7.4"]),
        B("14:45", "16:30", "topic", "Topic 8: Tools and MCPs", 8, ["8.1", "8.2", "8.3"]),
        B("16:30", "17:30", "recap", "Exam strategy, practice exam and wrap-up", note="Learners start the practice exam timed and finish it after class.")]


def mins(b):
    f = lambda t: int(t[:2]) * 60 + int(t[3:])
    return f(b["end"]) - f(b["start"])


def block_labs(b, core=True):
    if not b["skills"]:
        return []
    return [l for l in labs() if l["skill"] in b["skills"] and (l["core"] if core else True)]


def lab_ids(ls):
    """'Lab 1.1', 'Labs 1.1, 1.3' or 'Labs 2.3–2.9': consecutive labs in one domain collapse to a range."""
    if not ls:
        return ""
    runs = []
    for l in sorted(ls, key=lambda x: (x["domain"], x["n"])):
        if runs and runs[-1][-1]["domain"] == l["domain"] and runs[-1][-1]["n"] + 1 == l["n"]:
            runs[-1].append(l)
        else:
            runs.append([l])
    parts = [r[0]["id"] if len(r) == 1 else f"{r[0]['id']}–{r[-1]['id']}" for r in runs]
    return ("Labs " if len(ls) > 1 else "Lab ") + ", ".join(parts)
