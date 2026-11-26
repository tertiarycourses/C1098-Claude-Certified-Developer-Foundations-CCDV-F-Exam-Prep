# Claude Certified Developer - Foundations (CCDV-F) Exam Prep

Build, break and fix a real Claude application across all eight domains of Anthropic's Claude Certified Developer – Foundations (CCDV-F) exam.

| Course detail | Information |
|---|---|
| Course code | `C1098` |
| Programme | Non-WSQ |
| Duration | 2 days / 15 hours (9:30am – 5:30pm daily, 30-minute lunch) |
| Courseware release | Trainer deck, Lesson Plan and Learner Guide v1.3 (26 November 2026) |
| Exam covered | CCDV-F, exam guide v1.0: 53 items, 120 minutes, scaled pass mark 720 |
| Registration | [View course details and register](https://www.tertiarycourses.com.sg/claude-certified-developer-foundations-ccdv-f-exam-prep.html) |

## About the course

You learn the developer judgement the CCDV-F exam tests: when a workflow beats an agent, how the Claude API really behaves, where a rule must live in code, which model and effort level a requirement calls for, and how to keep untrusted text away from sensitive tools. Each skill is taught as a concept, then an exam-style question, then a lab you run on your own laptop.

## Learning outcomes

By the end of the course, you will be able to:

- Choose between a workflow and an agent, build a Claude agent loop with deterministic hooks, and apply subagent, memory and framework patterns.
- Turn requirements into Claude designs, use the Messages and Batches APIs correctly, and build, configure and release Claude apps safely.
- Configure Claude Code with CLAUDE.md, rules, skills, subagents and settings.json, and run it headless with JSON output and resumable sessions.
- Identify Claude API errors and stop reasons, choose a recovery for each, and use traces to separate integration faults from model-output faults.
- Explain tokens, sampling and thinking options, integrate through the SDK, choose a model tier by measurement, and cut cost with caching and batches.
- Write and iterate prompts against a labelled set, keep context lean with pruning and compaction, and validate structured output before use.
- Mitigate prompt injection and PII leaks, layer guardrails with least privilege, block destructive actions with hooks, and manage keys per environment.
- Write tools Claude uses well, with errors and approvals handled in the harness; build an MCP server; choose between tools, Skills and MCP.

## Topics covered

| Topic and exam domain | Weight | Skills |
|---|---:|---|
| 1. Agents and Workflows | 14.7% | Agent Architecture, Agent Construction with Claude, Agent Patterns and Frameworks |
| 2. Applications and Integration | 33.1% | Understanding Requirements, Systems Life Cycle, Claude API Mechanics, Software Engineering Foundations, Claude Application Design, Configuration Management |
| 3. Claude Code | 3.1% | Claude Code Operation |
| 4. Eval, Testing, and Debugging | 2.6% | Debugging and Error Handling |
| 5. Model Selection and Optimization | 16.8% | LLM Fundamentals, Technical Fundamentals, Model Selection and Tradeoffs, Cost and Token Management |
| 6. Prompt and Context Engineering | 11.0% | Context Engineering, Prompt Engineering, Output Handling |
| 7. Security and Safety | 8.1% | AI Application Security, Guardrails and Safe Deployment, Claude Hooks, Identity, Secrets, and Key Management |
| 8. Tools and MCPs | 10.6% | Tool Implementation, MCP Server Development, Agentic Customization |

## Labs

41 labs organised by exam domain (Lab 1.1 to Lab 8.5), all on one fictional support desk, Kestrel Outfitters. Each domain starts from a simple API call and builds up to its tasks. Labs are curl and Python scripts with step-by-step READMEs, run in a uv environment with the Anthropic SDK, the Claude Agent SDK and the MCP SDK. Every call uses Claude Haiku 5.5, and your API key stays in `labs/.env`. Setup and the full index: [labs/README.md](labs/README.md).

**Domain 1 · Agents and Workflows**

- [Lab 1.1 · Your first call to Claude: curl, then Python](labs/domain-1-agents-and-workflows/lab-1-first-api-call/)
- [Lab 1.2 · A workflow: route the ticket, then draft the reply](labs/domain-1-agents-and-workflows/lab-2-prompt-chain-and-router/)
- [Lab 1.3 · One tool call by hand: tool_use out, tool_result back](labs/domain-1-agents-and-workflows/lab-3-first-tool-call/)
- [Lab 1.4 · The agent loop, with a refund limit in code](labs/domain-1-agents-and-workflows/lab-4-agent-loop-with-a-gate/)
- [Lab 1.5 · The same agent on the Claude Agent SDK, with a hook](labs/domain-1-agents-and-workflows/lab-5-claude-agent-sdk/)
- [Lab 1.6 · A subagent reads the history, the lead gets a summary](labs/domain-1-agents-and-workflows/lab-6-subagent-summary/)

**Domain 2 · Applications and Integration**

- [Lab 2.1 · Turn each requirement into a check you can run](labs/domain-2-applications-and-integration/lab-1-requirements-to-checks/)
- [Lab 2.2 · Ship a prompt change only if the eval passes](labs/domain-2-applications-and-integration/lab-2-eval-gate/)
- [Lab 2.3 · The API remembers nothing: send the history](labs/domain-2-applications-and-integration/lab-3-conversation-state/)
- [Lab 2.4 · Stream the reply: curl events, then the SDK](labs/domain-2-applications-and-integration/lab-4-streaming/)
- [Lab 2.5 · Read a receipt image, then every stop_reason](labs/domain-2-applications-and-integration/lab-5-vision-and-stop-reasons/)
- [Lab 2.6 · Half price: tag tickets with the Batches API](labs/domain-2-applications-and-integration/lab-6-message-batches/)
- [Lab 2.7 · Ten tickets at once, retries on, one refund only](labs/domain-2-applications-and-integration/lab-7-async-and-retries/)
- [Lab 2.8 · One session per customer, tickets kept as data](labs/domain-2-applications-and-integration/lab-8-sessions-and-boundaries/)
- [Lab 2.9 · Pin the model, version the prompt, log the request id](labs/domain-2-applications-and-integration/lab-9-pin-and-log/)

**Domain 3 · Claude Code**

- [Lab 3.1 · CLAUDE.md and settings: what Claude Code follows](labs/domain-3-claude-code/lab-1-claude-md-and-settings/)
- [Lab 3.2 · Run Claude Code headless: JSON out, then resume](labs/domain-3-claude-code/lab-2-headless-json-and-resume/)
- [Lab 3.3 · Write a project skill and watch Claude use it](labs/domain-3-claude-code/lab-3-project-skill/)

**Domain 4 · Eval, Testing, and Debugging**

- [Lab 4.1 · Break the request on purpose: read 400, 401 and 404](labs/domain-4-eval-testing-and-debugging/lab-1-read-api-errors/)
- [Lab 4.2 · Retry what can recover, stop on the rest](labs/domain-4-eval-testing-and-debugging/lab-2-retry-or-stop/)
- [Lab 4.3 · Log every call to a trace file, then find the bad one](labs/domain-4-eval-testing-and-debugging/lab-3-trace-every-call/)

**Domain 5 · Model Selection and Optimization**

- [Lab 5.1 · Count tokens before you pay for them](labs/domain-5-model-selection-and-optimization/lab-1-count-tokens/)
- [Lab 5.2 · Effort low, medium, high: tokens, time and answer](labs/domain-5-model-selection-and-optimization/lab-2-thinking-and-effort/)
- [Lab 5.3 · The same call by hand and through the SDK](labs/domain-5-model-selection-and-optimization/lab-3-raw-http-vs-sdk/)
- [Lab 5.4 · Measure the cheapest model against the bar](labs/domain-5-model-selection-and-optimization/lab-4-does-haiku-meet-the-bar/)
- [Lab 5.5 · Cache the policy prefix and prove it on the bill](labs/domain-5-model-selection-and-optimization/lab-5-prompt-caching/)
- [Lab 5.6 · A spend cap the loop cannot cross](labs/domain-5-model-selection-and-optimization/lab-6-budget-guard/)

**Domain 6 · Prompt and Context Engineering**

- [Lab 6.1 · Give Claude the order record, not a guess](labs/domain-6-prompt-and-context-engineering/lab-1-facts-in-context/)
- [Lab 6.2 · Keep the case facts, drop the bulky records](labs/domain-6-prompt-and-context-engineering/lab-2-compact-the-history/)
- [Lab 6.3 · System prompt, XML tags and a clear role](labs/domain-6-prompt-and-context-engineering/lab-3-system-prompt-and-xml/)
- [Lab 6.4 · Zero-shot versus three examples, scored](labs/domain-6-prompt-and-context-engineering/lab-4-few-shot-scored/)
- [Lab 6.5 · JSON by schema, then the business-rule check](labs/domain-6-prompt-and-context-engineering/lab-5-structured-output/)

**Domain 7 · Security and Safety**

- [Lab 7.1 · A ticket asks for a refund. The gate says no.](labs/domain-7-security-and-safety/lab-1-prompt-injection/)
- [Lab 7.2 · Redact PII going in, check the reply going out](labs/domain-7-security-and-safety/lab-2-guardrails-and-pii/)
- [Lab 7.3 · A Claude Code hook that stops rm -rf](labs/domain-7-security-and-safety/lab-3-hook-blocks-rm/)
- [Lab 7.4 · Find the leaked key, then keep keys out](labs/domain-7-security-and-safety/lab-4-keys-out-of-code/)

**Domain 8 · Tools and MCPs**

- [Lab 8.1 · Fix the tool description, not the prompt](labs/domain-8-tools-and-mcps/lab-1-tool-descriptions/)
- [Lab 8.2 · Parallel tool calls, and an error Claude can act on](labs/domain-8-tools-and-mcps/lab-2-parallel-tools-and-errors/)
- [Lab 8.3 · Build a Kestrel MCP server and call it](labs/domain-8-tools-and-mcps/lab-3-build-an-mcp-server/)
- [Lab 8.4 · Plug your MCP server into Claude Code and the Agent SDK](labs/domain-8-tools-and-mcps/lab-4-mcp-with-claude/)
- [Lab 8.5 · Built-in tool, custom tool, Skill or MCP server?](labs/domain-8-tools-and-mcps/lab-5-tool-skill-or-mcp/)

## Practice exam

Finish with the full timed practice exam in the CCDV-F format (53 items, 120 minutes, every option explained): **[CCDV-F practice exam](https://exams.tertiaryinfotech.com/practice-exams/anthropic/anthropic-ccdv-foundations)**. Rerun the labs behind every miss.

## Course material

| Deliverable | File |
|---|---|
| Trainer slides | `courseware/C1098-Claude-Certified-Developer-Foundations-Trainer-Slides-v1.3.pptx` and `.pdf` |
| Lesson Plan | `courseware/LP-Claude-Certified-Developer-Foundations-v1.3.docx` and `.pdf` |
| Learner Guide | `courseware/LG-Claude-Certified-Developer-Foundations-v1.3.docx` and `.pdf`; Markdown copy `LG-Claude-Certified-Developer-Foundations-v1.3.md` |
| Labs | `labs/domain-N-<name>/lab-N-<slug>/` (scripts, README.md, README.pdf); environment in `labs/requirements.txt` |

The exam's content changes on 7 December 2026 (Anthropic Partner Academy). This release follows exam guide v1.0.

## What is public here

This repository holds the learner-facing package: the trainer slides, Lesson Plan, Learner Guide, every lab, and the build scripts that generate them (`build/`). This is a non-WSQ course with no assessment papers. Superseded material and source references are kept privately and are not published. No credentials are stored anywhere in the repository: each learner keeps their own API key in `labs/.env`, which is git-ignored.

The exam-style questions in the labs are original, written for this course from the public exam guide. They are not real exam items.

---

Course provider: **Tertiary Infotech Academy Pte Ltd** (UEN 201200696W) · [tertiarycourses.com.sg](https://www.tertiarycourses.com.sg/) · Claude, Claude Code and CCDV-F are Anthropic names; this course is independent of Anthropic.
