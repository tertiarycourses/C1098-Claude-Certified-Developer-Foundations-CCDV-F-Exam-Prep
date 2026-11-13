#!/usr/bin/env python3
"""Write labs/README.md and the course README.md from build/course.py and build/content/dN.py."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import course as CO  # noqa: E402

ROOT = Path(CO.ROOT); DOMS = CO.domains(); LABS = CO.labs()
core = sum(l["core"] for l in LABS)

# Each lab README is hand-written; its "## Exam angle" section is (re)generated here from the spec, so the
# question, options and answer can never drift from the deck and the Learner Guide.
for l in LABS:
    rp = ROOT / "labs" / l["folder"] / "README.md"
    if not rp.exists():
        raise SystemExit(f"missing {rp.relative_to(ROOT)}")
    body = rp.read_text().split("\n## Exam angle")[0].rstrip() + "\n"
    opts = "\n".join(f"- **{k}.** {v}" for k, v in sorted(l["options"].items()))
    wrong = " ".join(f"Why {k} fails: {v}" for k, v in sorted(l["wrong"].items()))
    rp.write_text(body + f"""
## Exam angle

An original exam-style question for this lab, written for this course from the exam guide. It is not a real exam item. Pick an answer before you read on.

{l['question']}

{opts}

**Answer: {l['answer']}.** {l['why']}

{wrong}

More practice: the full timed practice exam (53 items, 120 minutes) at {CO.PRACTICE_URL}
""")

doms = []
for d in DOMS:
    mine = [l for l in LABS if l["domain"] == d.DOMAIN]
    rows = "\n".join(f"| [Lab {l['id']}]({l['folder']}/) | {l['title']} | {l['skill']} | {', '.join('`' + f + '`' for f in l['files'] if f.endswith(('.sh', '.py')))} | {'In class' if l['core'] else 'Self-practice'} |" for l in mine)
    doms.append(f"""### Domain {d.DOMAIN} · {d.NAME} ({d.WEIGHT}%)

Folder: [`{CO.domain_folder(d)}/`]({CO.domain_folder(d)}/)

| Lab | Title | Skill | Scripts | When |
|---|---|---|---|---|
{rows}
""")
core = sum(l["core"] for l in LABS)
(ROOT / "labs" / "README.md").write_text(f"""# Labs · {CO.SHORT} (CCDV-F)

{len(LABS)} hands-on labs, organised by the eight exam domains: Lab 1.1 to Lab 8.5, one folder per domain and one folder per lab. Each domain starts from a simple API call and builds up to the tasks the exam guide lists. {core} labs run in class; the rest are for self-practice.

Every lab is a short **curl** script, a **Python** script, or both, with a README that walks you through it step by step and ends with an original exam-style question. All labs use one fictional company, **Kestrel Outfitters**, an outdoor-gear shop, and every call uses **Claude Haiku 5.5** (`claude-haiku-5-5`).

## Set up once (about 10 minutes)

### 1. Install uv

uv installs Python and the packages for you.

```bash
# macOS or Linux
curl -LsSf https://astral.sh/uv/install.sh | sh
# Windows (PowerShell)
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

Check it: `uv --version`.

### 2. Create the Python environment with the Claude SDKs

From this `labs` folder:

```bash
cd labs
uv venv --python 3.12                 # creates .venv: a private Python for these labs
source .venv/bin/activate             # Windows PowerShell: .venv\\Scripts\\Activate.ps1
uv pip install -r requirements.txt    # installs the pinned packages below
```

`requirements.txt` pins four packages:

| Package | Used for |
|---|---|
| `anthropic` | The Claude API SDK: messages, streaming, batches, token counting |
| `claude-agent-sdk` | The Claude Agent SDK, which brings its own Claude Code engine (Labs 1.5, 8.4, 8.5) |
| `mcp` | The Model Context Protocol SDK, used to build and call an MCP server (Labs 8.3, 8.4) |
| `python-dotenv` | Loads your API key from `.env` |

Prefer one command? `uv sync` reads `pyproject.toml` and builds the same `.venv`. Then run scripts with `uv run python <script>.py`, with no need to activate.

Activate the environment (`source .venv/bin/activate`) in every new terminal before you run a lab. Your prompt then starts with `(.venv)`.

### 3. Add your API key

```bash
cp .env.example .env                  # Windows: copy .env.example .env
```

Open `.env` and paste your key after `ANTHROPIC_API_KEY=`. Create a key in the Claude Console: https://platform.claude.com/settings/keys. Give it an expiry and set a workspace spend limit. A claude.ai Pro or Max plan does not include API usage.

`.env` is git-ignored: the key stays on your machine. Python scripts load it with `load_dotenv()`; the curl scripts load it through `env.sh`.

### 4. Check that everything works

```bash
cd domain-1-agents-and-workflows/lab-1-first-api-call
bash call.sh                          # curl: should print HTTP status: 200
python first_call.py                  # Python SDK: should print a reply and stop_reason: end_turn
```

### 5. For the Claude Code labs (3.1 to 3.3 and 7.3)

Install Claude Code with the native installer (https://code.claude.com/docs/en/setup), then check `claude --version`. With `ANTHROPIC_API_KEY` set, `claude -p` bills the same API key.

**On Windows,** run the `.sh` scripts in Git Bash or WSL. The Python scripts run in any terminal with the environment active.

## The labs

{chr(10).join(doms)}
## Shared files

| File | What it is |
|---|---|
| `requirements.txt`, `pyproject.toml` | The pinned packages for the uv environment |
| `.env.example` | Template for your `.env` with `ANTHROPIC_API_KEY` |
| `env.sh` | Sourced by every `.sh` script: loads the key from `.env` and sets `MODEL=claude-haiku-5-5` |
| `data/` | Kestrel's customers, orders, tickets and support policy. Ticket T-204 hides a prompt injection, T-205 carries personal data, T-206 asks for a refund above the agent's SGD 200 limit |

## Cost

Every lab uses `claude-haiku-5-5` at $0.10 per million input tokens and $0.50 per million output tokens. A run usually costs well under 2 US cents.

## Practice exam

When you have finished the labs, sit the full practice exam: 53 items in 120 minutes, in the CCDV-F format, with every option explained.

**[Start the CCDV-F practice exam]({CO.PRACTICE_URL})**

Rerun the labs of the domain behind every miss, and retake it until you score 80% or more.
""")

root_labs = "\n\n".join(f"**Domain {d.DOMAIN} · {d.NAME}**\n\n" + "\n".join(f"- [Lab {l['id']} · {l['title']}](labs/{l['folder']}/)" for l in LABS if l["domain"] == d.DOMAIN) for d in DOMS)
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

{len(LABS)} labs organised by exam domain (Lab 1.1 to Lab 8.5), all on one fictional support desk, Kestrel Outfitters. Each domain starts from a simple API call and builds up to its tasks. Labs are curl and Python scripts with step-by-step READMEs, run in a uv environment with the Anthropic SDK, the Claude Agent SDK and the MCP SDK. Every call uses Claude Haiku 5.5, and your API key stays in `labs/.env`. Setup and the full index: [labs/README.md](labs/README.md).

{root_labs}

## Practice exam

Finish with the full timed practice exam in the CCDV-F format (53 items, 120 minutes, every option explained): **[CCDV-F practice exam]({CO.PRACTICE_URL})**. Rerun the labs behind every miss.

## Course material

| Deliverable | File |
|---|---|
| Trainer slides | `courseware/{CO.DECK}.pptx` and `.pdf` |
| Lesson Plan | `courseware/{CO.LP}.docx` and `.pdf` |
| Learner Guide | `courseware/{CO.LG}.docx` and `.pdf`; Markdown copy `{CO.LG}.md` |
| Labs | `labs/domain-N-<name>/lab-N-<slug>/` (scripts, README.md, README.pdf); environment in `labs/requirements.txt` |

The exam's content changes on 7 December 2026 (Anthropic Partner Academy). This release follows exam guide v1.0.

## What is public here

This repository holds the learner-facing package: the trainer slides, Lesson Plan, Learner Guide, every lab, and the build scripts that generate them (`build/`). This is a non-WSQ course with no assessment papers. Superseded material and source references are kept privately and are not published. No credentials are stored anywhere in the repository: each learner keeps their own API key in `labs/.env`, which is git-ignored.

The exam-style questions in the labs are original, written for this course from the public exam guide. They are not real exam items.

---

Course provider: **{CO.ORG}** (UEN {CO.UEN}) · [tertiarycourses.com.sg](https://www.tertiarycourses.com.sg/) · Claude, Claude Code and CCDV-F are Anthropic names; this course is independent of Anthropic.
""")
print("wrote labs/README.md and README.md:", len(LABS), "labs,", len(DOMS), "domains")
