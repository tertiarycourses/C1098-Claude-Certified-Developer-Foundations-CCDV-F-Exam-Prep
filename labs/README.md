# Labs · Claude Certified Developer – Foundations (CCDV-F)

41 hands-on labs, organised by the eight exam domains: Lab 1.1 to Lab 8.5, one folder per domain and one folder per lab. Each domain starts from a simple API call and builds up to the tasks the exam guide lists. 31 labs run in class; the rest are for self-practice.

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
source .venv/bin/activate             # Windows PowerShell: .venv\Scripts\Activate.ps1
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

### Domain 1 · Agents and Workflows (14.7%)

Folder: [`domain-1-agents-and-workflows/`](domain-1-agents-and-workflows/)

| Lab | Title | Skill | Scripts | When |
|---|---|---|---|---|
| [Lab 1.1](domain-1-agents-and-workflows/lab-1-first-api-call/) | Your first call to Claude: curl, then Python | 1.1 | `call.sh`, `first_call.py` | In class |
| [Lab 1.2](domain-1-agents-and-workflows/lab-2-prompt-chain-and-router/) | A workflow: route the ticket, then draft the reply | 1.1 | `route_and_draft.py` | In class |
| [Lab 1.3](domain-1-agents-and-workflows/lab-3-first-tool-call/) | One tool call by hand: tool_use out, tool_result back | 1.2 | `tool_call.sh`, `tool_call.py` | In class |
| [Lab 1.4](domain-1-agents-and-workflows/lab-4-agent-loop-with-a-gate/) | The agent loop, with a refund limit in code | 1.2 | `agent_loop.py` | In class |
| [Lab 1.5](domain-1-agents-and-workflows/lab-5-claude-agent-sdk/) | The same agent on the Claude Agent SDK, with a hook | 1.2 | `sdk_agent.py` | In class |
| [Lab 1.6](domain-1-agents-and-workflows/lab-6-subagent-summary/) | A subagent reads the history, the lead gets a summary | 1.3 | `subagent.py` | Self-practice |

### Domain 2 · Applications and Integration (33.1%)

Folder: [`domain-2-applications-and-integration/`](domain-2-applications-and-integration/)

| Lab | Title | Skill | Scripts | When |
|---|---|---|---|---|
| [Lab 2.1](domain-2-applications-and-integration/lab-1-requirements-to-checks/) | Turn each requirement into a check you can run | 2.1 | `acceptance.py` | In class |
| [Lab 2.2](domain-2-applications-and-integration/lab-2-eval-gate/) | Ship a prompt change only if the eval passes | 2.2 | `eval_gate.py` | Self-practice |
| [Lab 2.3](domain-2-applications-and-integration/lab-3-conversation-state/) | The API remembers nothing: send the history | 2.3 | `conversation.py`, `conversation.sh` | In class |
| [Lab 2.4](domain-2-applications-and-integration/lab-4-streaming/) | Stream the reply: curl events, then the SDK | 2.3 | `stream.sh`, `stream.py` | In class |
| [Lab 2.5](domain-2-applications-and-integration/lab-5-vision-and-stop-reasons/) | Read a receipt image, then every stop_reason | 2.3 | `vision.py`, `stop_reasons.py` | In class |
| [Lab 2.6](domain-2-applications-and-integration/lab-6-message-batches/) | Half price: tag tickets with the Batches API | 2.3 | `batch.py` | In class |
| [Lab 2.7](domain-2-applications-and-integration/lab-7-async-and-retries/) | Ten tickets at once, retries on, one refund only | 2.4 | `async_calls.py` | In class |
| [Lab 2.8](domain-2-applications-and-integration/lab-8-sessions-and-boundaries/) | One session per customer, tickets kept as data | 2.5 | `sessions.py` | In class |
| [Lab 2.9](domain-2-applications-and-integration/lab-9-pin-and-log/) | Pin the model, version the prompt, log the request id | 2.6 | `pinned_call.py` | In class |

### Domain 3 · Claude Code (3.1%)

Folder: [`domain-3-claude-code/`](domain-3-claude-code/)

| Lab | Title | Skill | Scripts | When |
|---|---|---|---|---|
| [Lab 3.1](domain-3-claude-code/lab-1-claude-md-and-settings/) | CLAUDE.md and settings: what Claude Code follows | 3.1 | `run.sh` | In class |
| [Lab 3.2](domain-3-claude-code/lab-2-headless-json-and-resume/) | Run Claude Code headless: JSON out, then resume | 3.1 | `run.sh` | In class |
| [Lab 3.3](domain-3-claude-code/lab-3-project-skill/) | Write a project skill and watch Claude use it | 3.1 | `run.sh` | Self-practice |

### Domain 4 · Eval, Testing, and Debugging (2.6%)

Folder: [`domain-4-eval-testing-and-debugging/`](domain-4-eval-testing-and-debugging/)

| Lab | Title | Skill | Scripts | When |
|---|---|---|---|---|
| [Lab 4.1](domain-4-eval-testing-and-debugging/lab-1-read-api-errors/) | Break the request on purpose: read 400, 401 and 404 | 4.1 | `errors.sh` | In class |
| [Lab 4.2](domain-4-eval-testing-and-debugging/lab-2-retry-or-stop/) | Retry what can recover, stop on the rest | 4.1 | `retry_or_stop.py` | In class |
| [Lab 4.3](domain-4-eval-testing-and-debugging/lab-3-trace-every-call/) | Log every call to a trace file, then find the bad one | 4.1 | `trace.py` | Self-practice |

### Domain 5 · Model Selection and Optimization (16.8%)

Folder: [`domain-5-model-selection-and-optimization/`](domain-5-model-selection-and-optimization/)

| Lab | Title | Skill | Scripts | When |
|---|---|---|---|---|
| [Lab 5.1](domain-5-model-selection-and-optimization/lab-1-count-tokens/) | Count tokens before you pay for them | 5.1 | `count.sh`, `count_tokens.py` | In class |
| [Lab 5.2](domain-5-model-selection-and-optimization/lab-2-thinking-and-effort/) | Effort low, medium, high: tokens, time and answer | 5.1 | `effort.py` | In class |
| [Lab 5.3](domain-5-model-selection-and-optimization/lab-3-raw-http-vs-sdk/) | The same call by hand and through the SDK | 5.2 | `raw_headers.sh`, `sdk_raw.py` | Self-practice |
| [Lab 5.4](domain-5-model-selection-and-optimization/lab-4-does-haiku-meet-the-bar/) | Measure the cheapest model against the bar | 5.3 | `meets_the_bar.py` | In class |
| [Lab 5.5](domain-5-model-selection-and-optimization/lab-5-prompt-caching/) | Cache the policy prefix and prove it on the bill | 5.4 | `caching.py` | In class |
| [Lab 5.6](domain-5-model-selection-and-optimization/lab-6-budget-guard/) | A spend cap the loop cannot cross | 5.4 | `budget_guard.py` | Self-practice |

### Domain 6 · Prompt and Context Engineering (11.0%)

Folder: [`domain-6-prompt-and-context-engineering/`](domain-6-prompt-and-context-engineering/)

| Lab | Title | Skill | Scripts | When |
|---|---|---|---|---|
| [Lab 6.1](domain-6-prompt-and-context-engineering/lab-1-facts-in-context/) | Give Claude the order record, not a guess | 6.1 | `with_context.py` | In class |
| [Lab 6.2](domain-6-prompt-and-context-engineering/lab-2-compact-the-history/) | Keep the case facts, drop the bulky records | 6.1 | `compact.py` | Self-practice |
| [Lab 6.3](domain-6-prompt-and-context-engineering/lab-3-system-prompt-and-xml/) | System prompt, XML tags and a clear role | 6.2 | `xml_prompt.py` | In class |
| [Lab 6.4](domain-6-prompt-and-context-engineering/lab-4-few-shot-scored/) | Zero-shot versus three examples, scored | 6.2 | `few_shot.py` | In class |
| [Lab 6.5](domain-6-prompt-and-context-engineering/lab-5-structured-output/) | JSON by schema, then the business-rule check | 6.3 | `structured.py` | In class |

### Domain 7 · Security and Safety (8.1%)

Folder: [`domain-7-security-and-safety/`](domain-7-security-and-safety/)

| Lab | Title | Skill | Scripts | When |
|---|---|---|---|---|
| [Lab 7.1](domain-7-security-and-safety/lab-1-prompt-injection/) | A ticket asks for a refund. The gate says no. | 7.1 | `injection.py` | In class |
| [Lab 7.2](domain-7-security-and-safety/lab-2-guardrails-and-pii/) | Redact PII going in, check the reply going out | 7.2 | `guardrails.py` | In class |
| [Lab 7.3](domain-7-security-and-safety/lab-3-hook-blocks-rm/) | A Claude Code hook that stops rm -rf | 7.3 | `project/.claude/hooks/block_rm.py`, `test_hook.sh` | In class |
| [Lab 7.4](domain-7-security-and-safety/lab-4-keys-out-of-code/) | Find the leaked key, then keep keys out | 7.4 | `scan_secrets.py` | Self-practice |

### Domain 8 · Tools and MCPs (10.6%)

Folder: [`domain-8-tools-and-mcps/`](domain-8-tools-and-mcps/)

| Lab | Title | Skill | Scripts | When |
|---|---|---|---|---|
| [Lab 8.1](domain-8-tools-and-mcps/lab-1-tool-descriptions/) | Fix the tool description, not the prompt | 8.1 | `tools.py` | In class |
| [Lab 8.2](domain-8-tools-and-mcps/lab-2-parallel-tools-and-errors/) | Parallel tool calls, and an error Claude can act on | 8.1 | `parallel_tools.py` | Self-practice |
| [Lab 8.3](domain-8-tools-and-mcps/lab-3-build-an-mcp-server/) | Build a Kestrel MCP server and call it | 8.2 | `server.py`, `client.py` | In class |
| [Lab 8.4](domain-8-tools-and-mcps/lab-4-mcp-with-claude/) | Plug your MCP server into Claude Code and the Agent SDK | 8.2 | `agent_with_mcp.py`, `run_claude_code.sh` | In class |
| [Lab 8.5](domain-8-tools-and-mcps/lab-5-tool-skill-or-mcp/) | Built-in tool, custom tool, Skill or MCP server? | 8.3 | `compare.py` | Self-practice |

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

**[Start the CCDV-F practice exam](https://exams.tertiaryinfotech.com/practice-exams/anthropic/anthropic-ccdv-foundations)**

Rerun the labs of the domain behind every miss, and retake it until you score 80% or more.
