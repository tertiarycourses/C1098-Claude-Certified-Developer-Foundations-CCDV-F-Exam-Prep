# Claude Certified Developer - Foundations (CCDV-F) Exam Prep

Build, break and fix a real Claude application across all eight domains of Anthropic's Claude Certified Developer – Foundations (CCDV-F) exam.

| Course detail | Information |
|---|---|
| Course code | `C1098` |
| Programme | Non-WSQ |
| Duration | 2 days / 15 hours (9:30am – 5:30pm daily, 30-minute lunch) |
| Courseware release | Trainer deck, Lesson Plan and Learner Guide v1.0 (13 November 2026) |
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

28 labs on one fictional support desk, Kestrel Outfitters. Every lab runs live through your own Claude sign-in (`ant auth login`, no API key in code) or with `--offline` at no cost. Setup and the full index: [labs/README.md](labs/README.md).

1. [Route the easy tickets, give the agent only the hard ones](labs/lab-01-workflow-or-agent/) (skill 1.1)
2. [A refund limit the model can't talk its way past](labs/lab-02-agent-loop-with-a-gate/) (skill 1.2)
3. [Keep the noisy history out of the main thread](labs/lab-03-subagent-and-memory/) (skill 1.3)
4. [Let each requirement pick a design choice](labs/lab-04-requirements-to-design/) (skill 2.1)
5. [Ship a prompt change through an eval gate](labs/lab-05-release-with-an-eval-gate/) (skill 2.2)
6. [Read stop_reason, stream, and send an image](labs/lab-06-streaming-vision-and-stop-reasons/) (skill 2.3)
7. [Overnight tags at half price, matched by custom_id](labs/lab-07-batch-vs-realtime/) (skill 2.3)
8. [Concurrent calls, safe retries, one refund](labs/lab-08-async-retries-and-json/) (skill 2.4)
9. [Tickets are data; each customer gets a new session](labs/lab-09-content-boundaries-and-sessions/) (skill 2.5)
10. [Pin the model, version the prompt, log both](labs/lab-10-pin-models-and-version-prompts/) (skill 2.6)
11. [Which rules does Claude Code actually follow?](labs/lab-11-claude-md-and-settings/) (skill 3.1)
12. [Run a project skill headless, then resume it](labs/lab-12-skills-and-headless-mode/) (skill 3.1)
13. [Retry what can recover; fix, re-auth or stop the rest](labs/lab-13-error-types-and-recovery/) (skill 4.1)
14. [Trace six failures to the layer that caused them](labs/lab-14-trace-to-origin/) (skill 4.1)
15. [Count, cut, think, repeat: tokens and effort measured](labs/lab-15-tokens-thinking-and-effort/) (skill 5.1)
16. [One request by hand, one through the SDK](labs/lab-16-sdk-vs-raw-http/) (skill 5.2)
17. [The cheapest model that meets the bar wins](labs/lab-17-model-tier-shootout/) (skill 5.3)
18. [Cache the prefix, prove it, price 1,000 tickets](labs/lab-18-cost-and-prompt-caching/) (skill 5.4)
19. [Keep the case facts, drop the bulky records](labs/lab-19-prune-and-compact-context/) (skill 6.1)
20. [Score the prompt, change it, score it again](labs/lab-20-iterate-a-prompt-against-evals/) (skill 6.2)
21. [Valid JSON is not a valid refund](labs/lab-21-structured-output-validation/) (skill 6.3)
22. [The ticket asks for refunds. The gate says no.](labs/lab-22-prompt-injection-in-a-ticket/) (skill 7.1)
23. [Five attacks, four layers: which one catches what](labs/lab-23-layered-guardrails-and-pii/) (skill 7.2)
24. [A hook that stops rm -rf before it runs](labs/lab-24-hooks-block-destructive-actions/) (skill 7.3)
25. [Find the leaked keys, then keep them out](labs/lab-25-secrets-and-keys/) (skill 7.4)
26. [Fix the tool, not the prompt](labs/lab-26-tool-descriptions-and-errors/) (skill 8.1)
27. [A Kestrel inventory MCP server over stdio](labs/lab-27-build-an-mcp-server/) (skill 8.2)
28. [Built-in tool, custom tool, Skill or MCP server?](labs/lab-28-tool-skill-or-mcp/) (skill 8.3)

## Course material

| Deliverable | File |
|---|---|
| Trainer slides | `courseware/C1098-Claude-Certified-Developer-Foundations-Trainer-Slides-v1.0.pptx` and `.pdf` |
| Lesson Plan | `courseware/LP-Claude-Certified-Developer-Foundations-v1.0.docx` and `.pdf` |
| Learner Guide | `courseware/LG-Claude-Certified-Developer-Foundations-v1.0.docx` and `.pdf`; Markdown copy `LG-Claude-Certified-Developer-Foundations-v1.0.md` |
| Labs | `labs/lab-NN-<slug>/` (lab.py, README.md, README.pdf) |

The exam's content changes on 7 December 2026 (Anthropic Partner Academy). This release follows exam guide v1.0.

## What is public here

This repository holds the learner-facing package: the trainer slides, Lesson Plan, Learner Guide, every lab, and the build scripts that generate them (`build/`). This is a non-WSQ course with no assessment papers. Superseded material and source references are kept privately and are not published. No credentials are stored anywhere in the repository: labs sign in with your own `ant auth login` profile.

The exam-style questions in the labs are original, written for this course from the public exam guide. They are not real exam items.

---

Course provider: **Tertiary Infotech Academy Pte Ltd** (UEN 201200696W) · [tertiarycourses.com.sg](https://www.tertiarycourses.com.sg/) · Claude, Claude Code and CCDV-F are Anthropic names; this course is independent of Anthropic.
