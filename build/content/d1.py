"""Domain 1 · Agents and Workflows (14.7%). Content for the deck, Lesson Plan and Learner Guide.

SCHEMA (every content/dN.py follows it; build/deck/build_deck.py renders it):

DOMAIN, NAME, WEIGHT      domain number, guide name, exam weight in percent
SUB                       one line under the topic divider title (<= 110 chars)
LO                        the learning outcome for this domain, starting with a verb (<= 150 chars)
FOCUS                     one sentence for the trainer in the Lesson Plan ("Your job here: ...")
SKILLS                    {"1.1": dict(name, weight, guide, slides=[...], lg=dict(...))} in guide order
  guide                   the skill description, word for word from exam guide section 6
  slides                  2 or 3 concept slides, in teaching order. Every slide has kind, title (<= 62 chars),
                          sub (<= 115 chars) and notes (speaker notes, plain text, may be long). Kinds:
    flow      nodes=[(key, kind, text, col, row[, colspan])], edges=[(from, to[, label <= 14 chars])], cols=3..5, rows=1..4
              node kinds: start, proc, dec (hexagon decision), ok, bad, human, note, dark. Node text <= 60 chars.
    matrix    headers=[...], rows=[[...]], widths=[inches, summing to 12.25]; <= 6 rows, cells <= 90 chars
    compare   left=(head, body), right=(head, body), label=optional arrow label; left is the tempting/wrong side
    code      code="...", code_head="...", cards=[(head, body)] (<= 3, beside the code), compare=(lt, lb, rt, rb) optional
              code lines <= 52 chars, <= 11 lines
    tiles     items=[(head, body)] (4 or 6), cols=2 or 3
    chevrons  steps=[...] (3..5, each <= 60 chars), cards=[(head, body)] optional (<= 3, under the steps)
  lg                      Learner Guide text: summary (2-3 short paragraphs, \n\n between), points (4-6 bullets),
                          traps [(tempting answer, why it fails and what to pick)], check [(question, answer)] (2)
RECAP                     4-5 rows (situation, best answer, tempting answer) for the topic's "best vs tempting" slide
LABS                      one or more per skill: dict(id, skill, slug, title (<= 60 chars), core (in class?), minutes,
                          question, options {A..D}, answer, why, wrong {letter: reason}, trap, fix, see (each <= 150 chars),
                          cmds [shell lines run from the lab folder])
"""
DOMAIN, NAME, WEIGHT = 1, "Agents and Workflows", 14.7
SUB = "Workflow or agent, the loop every agent runs on, and the patterns and frameworks built around it."
LO = "Choose between a workflow and an agent, build a Claude agent loop with deterministic hooks, and apply subagent, memory and framework patterns."
FOCUS = "Your job here: make learners say why before they say agent. Most items in this domain reward the simplest design that meets the requirement."

SKILLS = {
"1.1": dict(name="Agent Architecture", weight=4.5,
  guide="Principles, patterns, and tradeoffs of agent and workflow architecture, including the decision criteria for using a workflow versus an agent, the structure of manager/supervisor hierarchies, and the role of subagents in improving task execution.",
  slides=[
    dict(kind="flow", title="Write the steps down first. If you can, it's a workflow.",
         sub="In a workflow your code picks the next step. In an agent, the model picks it from what it just found.",
         cols=4, rows=3,
         nodes=[("a", "start", "New task arrives", 0, 1), ("b", "dec", "Steps known before you see the input?", 1, 1),
                ("c", "ok", "Workflow: chain, route, parallelise", 2, 0), ("d", "dec", "Value worth the extra cost and latency?", 2, 1),
                ("e", "bad", "Single call or workflow. No agent.", 2, 2), ("f", "dec", "Mistakes caught and undone?", 3, 1),
                ("g", "ok", "Agent loop", 3, 0), ("h", "human", "Agent + human approval or hooks", 3, 2)],
         edges=[("a", "b"), ("b", "c", "yes"), ("b", "d", "no"), ("d", "e", "no"), ("d", "f", "yes"), ("f", "g", "yes"), ("f", "h", "no")],
         notes="Exam guide, Agent Architecture (4.5%): decision criteria for a workflow versus an agent, manager/supervisor hierarchies, and the role of subagents.\n\nAnthropic's Building effective agents starts from one rule: use the simplest solution that works, which may be no agent at all. Ask four things. Can you write the steps before you see the input? Is the result worth the extra cost and latency? Can a mistake be caught and undone? Does the process need a fixed, auditable order? A fixed, auditable process with an 'autonomous agent' option is the classic distractor: the workflow wins. The reverse also appears: an unpredictable path where a hard-coded decision tree keeps breaking, and the agent wins.\n\nAsk the room: an invoice pipeline always extracts, validates, then posts. Agent or workflow? (Workflow: known steps, auditors want the order fixed.)"),
    dict(kind="matrix", title="Five workflow patterns the exam can describe without naming",
         sub="From Anthropic's Building effective agents. Learn the shape, because the stem may only describe it.",
         headers=["Pattern", "What it does", "Good fit"], widths=[2.6, 5.6, 4.05],
         rows=[["Prompt chaining", "Each call works on the last one's output, with checks (gates) between", "Draft, check, then translate"],
               ["Routing", "Classify the input, send it down a specialised path", "Support tickets; easy questions to a cheaper model"],
               ["Parallelization", "Run subtasks at once (sectioning), or the same task several times (voting)", "Independent checks; a vote on a risky call"],
               ["Orchestrator-workers", "A lead splits work it can't predict and combines the results", "Code changes across an unknown set of files"],
               ["Evaluator-optimizer", "One call produces, another critiques, and the loop repeats", "Writing or translation against clear criteria"]],
         notes="These five names come from Anthropic's engineering post. A question may describe 'one model classifies the request, then the request goes to a specialised prompt' and expect you to see routing.\n\nManager or supervisor hierarchies are orchestrator-workers with a name on top: a lead splits the goal, hands pieces to workers and combines what they return. The cost: every worker sends its own requests, and the lead only knows what a worker reports. A thin summary loses information silently."),
    dict(kind="tiles", title="Subagents help when the side task is noisy, separate or risky",
         sub="They don't make a task smarter by default. Tightly linked steps get worse when you split them.",
         cols=2, items=[("Context isolation", "The noisy search runs in its own window and returns only findings. This is the main reason Claude Code gives."),
                        ("Least privilege", "Each subagent gets its own tools and permissions, such as a read-only reviewer."),
                        ("Specialisation", "Its own system prompt, and a cheaper model for simple reading."),
                        ("Parallelism", "Independent pieces run at the same time, then the lead combines them.")],
         notes="Trap: 'add subagents to improve quality'. Subagents pay off when the side work is noisy, independent, or needs different permissions. If steps depend tightly on each other, splitting them means more handoffs and more lost detail.\n\nCheck yourself: a coding task searches a large repo and the search output swamps the main conversation. What does a subagent fix? Context isolation. It reads everything in its own window and returns only the findings. It doesn't make the search itself smarter."),
  ],
  lg=dict(
    summary="The first architecture question is never which framework. It is whether the system needs an agent at all. In a workflow, your code decides the sequence of steps and the model does the work inside each step. In an agent, the model decides the next step in a loop, based on what it just found. Anthropic's advice is to use the simplest solution that works, and that is often a single call or a fixed workflow.\n\nChoose a workflow when you can write the steps down before you see the input, when the process must run in a fixed, auditable order, or when the extra cost and latency of an agent are not justified. Choose an agent when the path depends on what is discovered along the way, the result is worth the extra spend, and mistakes can be caught and undone. When mistakes can't be undone, add human approval or hooks, or stay with a workflow.\n\nManager or supervisor hierarchies split a goal between a lead and workers. Subagents improve a system in four specific ways: context isolation, least privilege, specialisation and parallelism. They do not improve tightly linked work, because every handoff can lose detail.",
    points=["Workflow: code chooses the steps. Agent: the model chooses the next step in a loop.",
            "Five workflow patterns: prompt chaining, routing, parallelization, orchestrator-workers, evaluator-optimizer.",
            "A fixed, auditable process is a workflow, even when an 'autonomous agent' option sounds more advanced.",
            "A lead agent only knows what workers report back, so worker summaries must carry the facts.",
            "Subagents earn their cost through context isolation, least privilege, specialisation or parallelism."],
    traps=[("Use an autonomous agent for an invoice pipeline that always extracts, validates and posts.", "The steps are known and auditors need the order. Pick the workflow."),
           ("Add subagents to make answers more accurate.", "Subagents isolate context and permissions. They don't raise quality on tightly linked steps, where handoffs lose detail.")],
    check=[("A pipeline always extracts invoice fields, validates them, then posts them to accounting. Agent or workflow?", "Workflow. The steps are known in advance and the order must be auditable."),
           ("A repo search floods the main conversation with output. What does a subagent fix?", "Context isolation: the search runs in its own window and only the findings come back.")])),

"1.2": dict(name="Agent Construction with Claude", weight=5.3,
  guide="Methods, tools, and platforms for constructing Claude agents, including the Claude Agent SDK, custom agent loops and harnesses, managed agent deployment models (self-hosted vs. Anthropic-hosted), and hooks for deterministic actions.",
  slides=[
    dict(kind="code", title="The loop runs on stop_reason, and nothing else",
         sub="Append Claude's turn, run every tool_use block, send all results back in one message, repeat.",
         code_head="The whole agent, in a custom loop",
         code='for _ in range(MAX_TURNS):  # runaway guard\n    r = client.messages.create(model=M,\n        max_tokens=16000, tools=TOOLS,\n        messages=msgs)\n    msgs.append({"role": "assistant",\n                 "content": r.content})\n    if r.stop_reason != "tool_use":\n        return r  # end_turn, max_tokens...\n    res = [run(b) for b in r.content\n           if b.type == "tool_use"]\n    msgs.append({"role": "user", "content": res})',
         cards=[("Keep the tool_use turn", "History must hold Claude's request, or the result has nothing to answer."),
                ("One message, every result", "Splitting results across messages teaches Claude to stop calling tools in parallel."),
                ("Cap is a guard", "MAX_TURNS stops a runaway. stop_reason says the work is done.")],
         compare=("Stop on a turn cap or on 'sounds finished'", "Cuts off long healthy runs; lets short broken ones spin.", "Stop when stop_reason isn't tool_use", "Then branch: end_turn, max_tokens, refusal, pause_turn."),
         notes="This is Lab 02's loop. Walk it line by line. Three habits the exam checks: append the assistant turn before the results; return every tool_result in a single user message, each with its matching tool_use_id; end on stop_reason, not on text or an iteration count. The Agent SDK sets no turn or budget limit by default, so set max_turns and max_budget_usd yourself.\n\nCheck the other stop reasons too: max_tokens means the answer was cut off, refusal means a safety classifier declined (check stop_details), pause_turn means a long server-tool turn paused and should be continued."),
    dict(kind="matrix", title="Four ways to build: who runs the loop, where tools run",
         sub="Tool runner and Agent SDK are different products. Managed Agents is the only one Anthropic hosts.",
         headers=["Option", "Loop runs in", "Tools run in", "Choose it when"], widths=[2.75, 2.6, 2.6, 4.3],
         rows=[["Client SDK, manual loop", "Your code", "Your code", "You want full control of every turn"],
               ["Client SDK, tool runner (beta)", "SDK helper, your process", "Your code", "Custom tools without writing the loop"],
               ["Claude Agent SDK", "Claude Code as a library", "Your infrastructure", "A coding or file agent with built-in Read, Edit, Bash, hooks"],
               ["Managed Agents (beta)", "Anthropic", "Anthropic sandbox, or yours", "Long-running, stateful or scheduled work, no runtime to build"]],
         notes="The tool runner is a helper inside the ordinary anthropic SDK (client.beta.messages.tool_runner) and only loops over tools you define. The Claude Agent SDK is Claude Code packaged as a library, with built-in file, shell and web tools, permissions, hooks, subagents, sessions and MCP. You host both.\n\nManaged Agents runs the loop on Anthropic's side. Even with a self-hosted sandbox, tool inputs and outputs still pass through Anthropic so the model can read them. If a requirement says tool data must never leave your infrastructure, a self-hosted Managed Agents sandbox does not meet it. Managed Agents is beta, not ZDR-eligible, and not on Bedrock, Google-managed Vertex or Foundry."),
    dict(kind="flow", title="A prompt asks. A hook enforces.",
         sub="A hook runs every time its event fires, whatever the model decided. That's how 'always' becomes a rule.",
         cols=4, rows=3,
         nodes=[("a", "start", "Claude emits a tool call", 0, 1), ("b", "dec", "PreToolUse: breaks a rule?", 1, 1),
                ("c", "human", "Deny with a reason Claude can act on", 1, 2), ("d", "proc", "Tool runs", 2, 1),
                ("e", "proc", "PostToolUse: log, normalise, redact", 3, 1), ("f", "ok", "Claude reads a clean result", 3, 2),
                ("n", "note", "Money, deletion, data out: a hook, not just the prompt", 0, 0, 3)],
         edges=[("a", "b"), ("b", "c", "yes"), ("b", "d", "no"), ("d", "e"), ("e", "f")],
         notes="Hooks appear in three places on the blueprint: Agent Construction (D1), Claude Hooks (D7) and guardrails (D7). Study them once. In Lab 02 the gate function plays the role of a PreToolUse hook: it runs before issue_refund on every call and denies refunds over SGD 200 with a reason, which comes back as an error tool_result. Claude reads the reason and escalates.\n\nRun Lab 02 live and then with --no-gate. With the gate off, the rule is only in the prompt. It may hold, but nothing guarantees it."),
  ],
  lg=dict(
    summary="Every Claude agent runs the same loop. Your code sends the conversation and the tool definitions. When Claude wants a tool, the response ends with stop_reason tool_use. Your code appends Claude's turn to the history, runs every tool_use block, and sends all the tool_result blocks back in one user message. The loop ends when stop_reason is anything other than tool_use. An iteration cap is only a runaway guard.\n\nThere are four ways to build that loop. With the client SDK you can write it yourself or use the beta tool runner, and either way you supply every tool. The Claude Agent SDK is Claude Code as a library, with built-in file, shell and web tools, hooks, subagents and sessions, hosted on your infrastructure. Managed Agents, in beta, runs the loop on Anthropic's side, in Anthropic's sandbox or a self-hosted one. Tool inputs and outputs still pass through Anthropic either way.\n\nHooks turn 'always do X' into a rule. A PreToolUse hook can deny a call before it runs. A PostToolUse hook can log, normalise or redact the result before Claude reads it.",
    points=["Drive the loop from stop_reason. Treat MAX_TURNS as a runaway guard only.",
            "Append the assistant turn, then return every tool_result in one user message with matching ids.",
            "Tool runner (client SDK helper) is not the Agent SDK (Claude Code as a library). You host both.",
            "Managed Agents runs the loop at Anthropic. A self-hosted sandbox still sends tool data through Anthropic.",
            "Business rules with money, deletion or data exposure attached belong in a hook, not only in a prompt."],
    traps=[("Stop the loop when the reply text says 'done', or after N turns.", "Text and counts are not completion signals. Stop when stop_reason is not tool_use."),
           ("Use a self-hosted Managed Agents sandbox so data never leaves your network.", "Tool results still flow through Anthropic. Use the Agent SDK or your own loop on your own infrastructure.")],
    check=[("Your team wants an agent that edits files and runs shell commands in your own containers, with no custom tool code. Which option fits?", "The Claude Agent SDK: built-in tools, hosted by you."),
           ("Why is an iteration cap a poor primary stop condition?", "It cuts off long healthy runs and lets short broken ones spin. Use stop_reason, and keep the cap as a guard.")])),

"1.3": dict(name="Agent Patterns and Frameworks", weight=4.9,
  guide="Common agent design patterns (tool-use loops, sub-agents, memory, context-window management) and agentic abstraction frameworks (e.g., Strands, LangGraph, PydanticAI) for building agents and workflows for multi-step tasks.",
  slides=[
    dict(kind="tiles", title="Four patterns, whatever you build on",
         sub="A framework only changes how much of each pattern you write yourself, and how much you can still see.",
         cols=2, items=[("Tool-use loop", "Each step depends on the last: stop_reason tool_use, run the tool, return a tool_result."),
                        ("Sub-agents", "Noisy or parallel side work in its own context window, with its own tools."),
                        ("Memory", "Knowledge that outlives one window or session: memory tool files, CLAUDE.md, memory stores."),
                        ("Context-window management", "Long runs that outgrow the window: clear old tool results, compact, fetch just in time.")],
         notes="The memory tool is client-side: Claude reads and writes files under /memories on storage you control. In Claude Code, CLAUDE.md and auto memory carry knowledge across sessions. Managed Agents has memory stores. Context-window management connects to Domain 6: tool result clearing, compaction and just-in-time retrieval.\n\nLab 03 shows two of these at once: a subagent keeps raw ticket history out of the main thread, and a memory file carries the summary into the next session."),
    dict(kind="matrix", title="Pick the layer that matches the job",
         sub="The guide names Strands, LangGraph and PydanticAI as examples. Expect tradeoffs, not their APIs.",
         headers=["Situation", "Leaning", "Why"], widths=[4.4, 2.9, 4.95],
         rows=[["Simple loop, one provider, need to see every prompt", "Client SDK", "Nothing hidden, easiest to debug"],
               ["Coding or filesystem agent with built-in tools", "Claude Agent SDK", "Read, Edit, Bash, hooks and subagents built in"],
               ["Graph of fixed and model steps, durable state, human approvals", "LangGraph", "Graph state, durable execution, human-in-the-loop"],
               ["Typed inputs and outputs in a Python codebase", "PydanticAI", "Built around Pydantic validation"],
               ["Light agent loop with swappable model providers", "Strands Agents", "Provider choice matters more than features"]],
         notes="Summaries from each project's own docs. LangGraph: a low-level orchestration runtime of graphs, shared state, durable execution, streaming and human-in-the-loop. PydanticAI: a Python agent framework built on Pydantic's typed validation. Strands Agents: an agents SDK with swappable model providers, including Anthropic.\n\nOne caution worth saying aloud: features only recently added to the Claude API may not be in a framework yet. Check before you depend on one."),
    dict(kind="compare", title="Start with the API. Add a framework when it earns its place.",
         sub="Anthropic's most successful teams used simple, composable patterns rather than complex frameworks.",
         left=("Adopt a framework on day one", "Layers hide the real prompts and responses.\nWrong assumptions about the hidden layer are a common source of errors.\nNew API features may not be supported yet."),
         right=("Start with the client SDK", "You see every request and response.\nAdd LangGraph or similar for durable graphs, checkpoints or many providers.\nKnow what the framework does underneath."),
         label="earn it",
         notes="From Anthropic's Building effective agents: start with the API directly; many patterns take a few lines of code. Frameworks can add abstraction that hides the prompts and responses and makes debugging harder.\n\nExam angle: a team needs long runs that survive restarts, with a person approving some steps, across a graph of fixed and model-driven nodes. That's LangGraph. A team that needs to see every prompt for a simple single-provider loop: client SDK."),
  ],
  lg=dict(
    summary="Four patterns recur in every agent, whatever it is built on. The tool-use loop handles multi-step work where each step depends on the last. Sub-agents take noisy or parallel side work into their own context window. Memory keeps knowledge past one context window or one session: the client-side memory tool, CLAUDE.md and auto memory in Claude Code, and memory stores in Managed Agents. Context-window management keeps long runs inside the window by clearing old tool results, compacting history and fetching data just in time.\n\nFrameworks package these patterns. The guide names three examples. LangGraph is a low-level runtime for graphs of shared state with durable execution and human-in-the-loop steps. PydanticAI is a Python agent framework built around typed validation. Strands Agents is an agents SDK with swappable model providers.\n\nAnthropic's guidance is to start with the API, because many patterns take a few lines of code, and to add a framework only when it earns its place. Frameworks can hide the prompts and responses, which makes failures harder to debug, and they may lag new API features.",
    points=["Tool-use loop, sub-agents, memory and context-window management are the four recurring patterns.",
            "Memory tool files, CLAUDE.md and memory stores carry knowledge across sessions; the context window does not.",
            "LangGraph: graph state, durable execution, human-in-the-loop. PydanticAI: typed validation. Strands: swappable providers.",
            "Start with the client SDK; adopt a framework when you need what it adds, and learn what it does underneath."],
    traps=[("Adopt a framework first so the team doesn't have to learn the API.", "Frameworks hide prompts and responses and may lag new features. Start with the API and add a framework when it earns its place."),
           ("Rely on the context window to remember yesterday's session.", "Each session starts empty. Use memory files, CLAUDE.md or a memory store.")],
    check=[("A team needs runs that survive restarts, with a person approving some steps, across a graph of fixed and model-driven nodes. Which named framework fits best?", "LangGraph: durable execution, graph state and human-in-the-loop are its focus."),
           ("What is the main risk of adopting a framework early?", "It can hide the prompts and responses, which makes failures harder to debug.")])),
}

RECAP = [
    ("A fixed, auditable process with known steps", "A workflow: chain, route or parallelise", "An autonomous agent because it sounds more capable"),
    ("A path that depends on what the agent finds", "An agent loop driven by stop_reason", "A hard-coded decision tree that keeps breaking"),
    ("A business rule with money attached", "A PreToolUse hook or gate that denies in code", "A firmer sentence in the system prompt"),
    ("Tool data must never leave your network", "Agent SDK or your own loop, on your infrastructure", "A self-hosted Managed Agents sandbox"),
    ("A noisy search floods the main context", "A subagent that returns only findings", "A bigger context window"),
]

LABS = [
    dict(id=1, skill="1.1", slug="workflow-or-agent", title="Route the easy tickets, give the agent only the hard ones", core=True, minutes=15,
         question="Kestrel's support desk gets 12 ticket types. Nine follow fixed steps (order status, shipping times, size exchange). Three need open-ended investigation. The team plans to send every ticket through one autonomous agent. What design best balances cost, auditability and capability?",
         options={"A": "Send all 12 types through one agent loop with a detailed system prompt per type, so a single design handles every ticket.",
                  "B": "Write a hard-coded decision tree for all 12 types, with extra branches for the three open-ended ones, so every path is auditable.",
                  "C": "Classify each ticket with one cheap call, run fixed workflows for the nine known types, and send the other three to the agent.",
                  "D": "Keep the single agent but run it on the largest model with extended thinking, so it makes fewer mistakes on the routine tickets."},
         answer="C", why="Routing is the workflow pattern for this: a cheap classifier sends known ticket types down fixed, auditable paths, and the agent's cost and freedom are spent only where the path can't be written down.",
         wrong={"A": "Pays agent cost and latency on tickets whose steps are known, and loses a fixed audit trail.", "B": "Breaks on the open-ended tickets, where the next step depends on what is found.", "D": "Raises cost on every ticket and does not change the architecture problem."},
         trap="Every ticket goes through one autonomous agent, including the nine with fixed steps.",
         fix="One cheap routing call; fixed workflows for known ticket types; the agent loop only for open-ended ones.",
         see="Calls, tokens and cost for both designs over all 12 tickets, side by side, with the routing decision for each.",
         cmds=["uv run lab.py --offline", "uv run lab.py"]),
    dict(id=2, skill="1.2", slug="agent-loop-with-a-gate", title="A refund limit the model can't talk its way past", core=True, minutes=15,
         question="A support agent built with the Claude API can refund orders. The system prompt says 'Never refund more than SGD 200 without a supervisor.' About 1 in 40 refund conversations still ends with a refund above SGD 200. What is the most reliable fix?",
         options={"A": "Check every issue_refund call in code before it runs, and deny ones above SGD 200 with a reason the model can act on.",
                  "B": "Repeat the limit in capital letters at the end of the system prompt, where the latest instructions get the most attention.",
                  "C": "Add three few-shot examples of the agent refusing refunds above SGD 200 and escalating, so the model learns the behaviour.",
                  "D": "Cap the loop at five turns, so a conversation ends before the agent has enough turns to reach a large refund."},
         answer="A", why="A check in code runs on every call, whatever the model decided, so the failure rate drops to zero. The denial reason comes back as an error tool_result, and Claude escalates.",
         wrong={"B": "It makes the rule more likely to be followed, never certain.", "C": "Examples are guidance, not enforcement, so the rule is still only likely to hold.", "D": "Cuts off healthy runs and does nothing about a refund made on turn three."},
         trap="The SGD 200 limit lives only in the system prompt, so it holds most of the time.",
         fix="A gate runs before issue_refund on every call and denies amounts above SGD 200 with a reason.",
         see="The gate denies the SGD 649 refund, Claude escalates with a full summary, and the loop ends on end_turn.",
         cmds=["uv run lab.py --offline", "uv run lab.py", "uv run lab.py --no-gate"]),
    dict(id=3, skill="1.3", slug="subagent-and-memory", title="Keep the noisy history out of the main thread", core=False, minutes=15,
         question="A support agent must answer 'Has this customer had problems before?' by reading every past ticket and order for the customer. The raw history fills the agent's context and later answers in the same session get worse. Which change fixes the cause?",
         options={"A": "Move to a model with a 1M-token context window, so the full history fits beside the conversation and nothing is dropped.",
                  "B": "Put the full history in the system prompt with cache_control, so later turns read it from cache at a tenth of the price.",
                  "C": "Add a system prompt rule telling the agent to ignore history older than 90 days and focus on tickets relevant to the question.",
                  "D": "Let a subagent read the raw history in its own context and return a short structured summary, saved to a memory file for later sessions."},
         answer="D", why="Context isolation keeps the raw reading out of the main thread, and a memory file carries the result into later sessions instead of re-reading everything.",
         wrong={"A": "Delays the problem; a bigger window filled with noise still degrades answers and costs more.", "B": "Caching reduces cost, not the noise the model has to read.", "C": "The noise is still in context; a prompt can't remove it."},
         trap="The main agent reads every raw ticket and order itself, and its context keeps growing.",
         fix="A subagent reads the history in its own window and returns a short summary, saved to a memory file.",
         see="Main-thread input tokens with and without the subagent, and the memory file reused in a second session.",
         cmds=["uv run lab.py --offline", "uv run lab.py"]),
]
