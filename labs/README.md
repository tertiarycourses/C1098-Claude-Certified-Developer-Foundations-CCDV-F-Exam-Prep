# Labs · Claude Certified Developer – Foundations (CCDV-F)

28 labs, one folder each, all on the same fictional company: **Kestrel Outfitters**, an outdoor-gear shop whose support desk grows from one API call to a secured, budgeted, tool-using system. 20 labs run in class; the rest are for self-practice.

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
| [01](lab-01-workflow-or-agent/) | Route the easy tickets, give the agent only the hard ones | 1.1 | In class |
| [02](lab-02-agent-loop-with-a-gate/) | A refund limit the model can't talk its way past | 1.2 | In class |
| [03](lab-03-subagent-and-memory/) | Keep the noisy history out of the main thread | 1.3 | Self-practice |
| [04](lab-04-requirements-to-design/) | Let each requirement pick a design choice | 2.1 | In class |
| [05](lab-05-release-with-an-eval-gate/) | Ship a prompt change through an eval gate | 2.2 | Self-practice |
| [06](lab-06-streaming-vision-and-stop-reasons/) | Read stop_reason, stream, and send an image | 2.3 | In class |
| [07](lab-07-batch-vs-realtime/) | Overnight tags at half price, matched by custom_id | 2.3 | In class |
| [08](lab-08-async-retries-and-json/) | Concurrent calls, safe retries, one refund | 2.4 | In class |
| [09](lab-09-content-boundaries-and-sessions/) | Tickets are data; each customer gets a new session | 2.5 | In class |
| [10](lab-10-pin-models-and-version-prompts/) | Pin the model, version the prompt, log both | 2.6 | In class |
| [11](lab-11-claude-md-and-settings/) | Which rules does Claude Code actually follow? | 3.1 | In class |
| [12](lab-12-skills-and-headless-mode/) | Run a project skill headless, then resume it | 3.1 | Self-practice |
| [13](lab-13-error-types-and-recovery/) | Retry what can recover; fix, re-auth or stop the rest | 4.1 | In class |
| [14](lab-14-trace-to-origin/) | Trace six failures to the layer that caused them | 4.1 | Self-practice |
| [15](lab-15-tokens-thinking-and-effort/) | Count, cut, think, repeat: tokens and effort measured | 5.1 | In class |
| [16](lab-16-sdk-vs-raw-http/) | One request by hand, one through the SDK | 5.2 | Self-practice |
| [17](lab-17-model-tier-shootout/) | The cheapest model that meets the bar wins | 5.3 | In class |
| [18](lab-18-cost-and-prompt-caching/) | Cache the prefix, prove it, price 1,000 tickets | 5.4 | In class |
| [19](lab-19-prune-and-compact-context/) | Keep the case facts, drop the bulky records | 6.1 | In class |
| [20](lab-20-iterate-a-prompt-against-evals/) | Score the prompt, change it, score it again | 6.2 | In class |
| [21](lab-21-structured-output-validation/) | Valid JSON is not a valid refund | 6.3 | In class |
| [22](lab-22-prompt-injection-in-a-ticket/) | The ticket asks for refunds. The gate says no. | 7.1 | In class |
| [23](lab-23-layered-guardrails-and-pii/) | Five attacks, four layers: which one catches what | 7.2 | Self-practice |
| [24](lab-24-hooks-block-destructive-actions/) | A hook that stops rm -rf before it runs | 7.3 | In class |
| [25](lab-25-secrets-and-keys/) | Find the leaked keys, then keep them out | 7.4 | Self-practice |
| [26](lab-26-tool-descriptions-and-errors/) | Fix the tool, not the prompt | 8.1 | In class |
| [27](lab-27-build-an-mcp-server/) | A Kestrel inventory MCP server over stdio | 8.2 | In class |
| [28](lab-28-tool-skill-or-mcp/) | Built-in tool, custom tool, Skill or MCP server? | 8.3 | Self-practice |

## Shared files

- `kit/ccdvf.py`: sign-in, the `--offline` scripted client, cost estimates, PASS/FAIL checks.
- `kit/data/`: the Kestrel customers, orders, tickets and support policy. Ticket T-204 hides a prompt injection, T-205 carries personal data, T-206 asks for a refund above the agent's limit.
