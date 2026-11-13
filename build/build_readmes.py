#!/usr/bin/env python3
"""Write labs/README.md and the course README.md from build/course.py and build/content/dN.py."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import course as CO  # noqa: E402

ROOT = Path(CO.ROOT); DOMS = CO.domains(); LABS = CO.labs()
core = sum(l["core"] for l in LABS)

lab_rows = "\n".join(f"| [{l['id']:02d}]({l['folder']}/) | {l['title']} | {l['skill']} | {'In class' if l['core'] else 'Self-practice'} |" for l in LABS)
(ROOT / "labs" / "README.md").write_text(f"""# Labs · {CO.SHORT} (CCDV-F)

{len(LABS)} labs, one folder each, all on the same fictional company: **Kestrel Outfitters**, an outdoor-gear shop whose support desk grows from one API call to a secured, budgeted, tool-using system. {core} labs run in class; the rest are for self-practice.

Each lab is one exam-style question plus `lab.py`, a small program that runs the right design (and often the tempting one behind a flag), prints the evidence and ends with PASS/FAIL checks and an exam takeaway. The questions are original, written for this course from the exam guide. They are not real exam items.

## Set up once

1. Install [uv](https://docs.astral.sh/uv/). It brings Python and the Anthropic SDK; you don't install packages yourself.
2. Install the Anthropic CLI, `ant`. Mac: `brew install anthropics/tap/ant`. Windows or Linux: the release zip from https://github.com/anthropics/anthropic-cli/releases
3. Sign in: `ant auth login`, then pick your Claude Console organisation and workspace. Check with `ant auth status`.
4. For Topic 3 (Labs 11 and 12) and Lab 24, install Claude Code and sign in with `claude auth login`.

The sign-in is a Claude Console (API) account. A claude.ai Pro or Max plan does not include API usage. If `ANTHROPIC_API_KEY` is set in your shell, it overrides the `ant` sign-in.

## Run a lab

```bash
cd labs/lab-02-agent-loop-with-a-gate
uv run lab.py --offline   # scripted replies: free, no sign-in, same code path
uv run lab.py             # live: your sign-in, about 0.1 US cents on Haiku
uv run lab.py --help      # the lab's own flags
```

Labs default to `claude-haiku-5-5` ($0.10 / $0.50 per million input / output tokens). Pass `--model claude-sonnet-5-5`, or set `CCDVF_MODEL`, to compare. Run from a terminal, not the editor's Run button: `uv run` installs the `anthropic` package from the script header.

## The labs

| Lab | Title | Skill | When |
|---|---|---|---|
{lab_rows}

## Shared files

- `kit/ccdvf.py`: sign-in, the `--offline` scripted client, cost estimates, PASS/FAIL checks.
- `kit/data/`: the Kestrel customers, orders, tickets and support policy. Ticket T-204 hides a prompt injection, T-205 carries personal data, T-206 asks for a refund above the agent's limit.
""")

root_labs = "\n".join(f"{l['id']}. [{l['title']}](labs/{l['folder']}/) (skill {l['skill']})" for l in LABS)
topic_rows = "\n".join(f"| {d.DOMAIN}. {d.NAME} | {d.WEIGHT}% | {', '.join(v['name'] for v in d.SKILLS.values())} |" for d in DOMS)
lo = "\n".join(f"- {d.LO}" for d in DOMS)
(ROOT / "README.md").write_text(f"""# {CO.TITLE}

Build, break and fix a real Claude application across all eight domains of Anthropic's Claude Certified Developer – Foundations (CCDV-F) exam.

| Course detail | Information |
|---|---|
| Course code | `{CO.CODE}` |
| Programme | Non-WSQ |
| Duration | {CO.DURATION} |
| Courseware release | Trainer deck, Lesson Plan and Learner Guide v{CO.VERSION} ({CO.DATE}) |
| Exam covered | CCDV-F, exam guide v1.0: 53 items, 120 minutes, scaled pass mark 720 |
| Registration | [View course details and register]({CO.COURSE_PAGE}) |

## About the course

You learn the developer judgement the CCDV-F exam tests: when a workflow beats an agent, how the Claude API really behaves, where a rule must live in code, which model and effort level a requirement calls for, and how to keep untrusted text away from sensitive tools. Each skill is taught as a concept, then an exam-style question, then a lab you run on your own laptop.

## Learning outcomes

By the end of the course, you will be able to:

{lo}

## Topics covered

| Topic and exam domain | Weight | Skills |
|---|---:|---|
{topic_rows}

## Labs

{len(LABS)} labs on one fictional support desk, Kestrel Outfitters. Every lab runs live through your own Claude sign-in (`ant auth login`, no API key in code) or with `--offline` at no cost. Setup and the full index: [labs/README.md](labs/README.md).

{root_labs}

## Course material

| Deliverable | File |
|---|---|
| Trainer slides | `courseware/{CO.DECK}.pptx` and `.pdf` |
| Lesson Plan | `courseware/{CO.LP}.docx` and `.pdf` |
| Learner Guide | `courseware/{CO.LG}.docx` and `.pdf`; Markdown copy `{CO.LG}.md` |
| Labs | `labs/lab-NN-<slug>/` (lab.py, README.md, README.pdf) |

The exam's content changes on 7 December 2026 (Anthropic Partner Academy). This release follows exam guide v1.0.

## What is public here

This repository holds the learner-facing package: the trainer slides, Lesson Plan, Learner Guide, every lab, and the build scripts that generate them (`build/`). This is a non-WSQ course with no assessment papers. Superseded material and source references are kept privately and are not published. No credentials are stored anywhere in the repository: labs sign in with your own `ant auth login` profile.

The exam-style questions in the labs are original, written for this course from the public exam guide. They are not real exam items.

---

Course provider: **{CO.ORG}** (UEN {CO.UEN}) · [tertiarycourses.com.sg](https://www.tertiarycourses.com.sg/) · Claude, Claude Code and CCDV-F are Anthropic names; this course is independent of Anthropic.
""")
print("wrote labs/README.md and README.md:", len(LABS), "labs,", len(DOMS), "domains")
