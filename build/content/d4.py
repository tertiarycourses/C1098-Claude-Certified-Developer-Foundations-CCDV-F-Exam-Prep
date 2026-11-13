"""Domain 4 · Eval, Testing, and Debugging (2.6%). Content for the deck, Lesson Plan and Learner Guide.
Follows the SCHEMA in content/d1.py."""
DOMAIN, NAME, WEIGHT = 4, "Eval, Testing, and Debugging", 2.6
SUB = "Name the failure, pick a recovery that can work, read the trace, and find the layer that broke."
LO = "Identify Claude API errors and stop reasons, choose a recovery for each, and use traces to separate integration faults from model-output faults."
FOCUS = "Your job here: make learners name the failure before they fix it. Most wrong answers retry what can't succeed, or blame the model for an integration bug."

SKILLS = {
"4.1": dict(name="Debugging and Error Handling", weight=2.6,
  guide="Debugging and error handling techniques for Claude applications, including error type identification, recovery strategy selection, trace analysis to identify failure modes, and problem origin isolation between the integration layer and model output.",
  slides=[
    dict(kind="matrix", title="Name the failure, then pick one of five recoveries",
         sub="Retry only what a retry can fix. An HTTP 200 still needs its stop_reason read.",
         headers=["What you see", "What it means", "Recovery"], widths=[3.0, 4.7, 4.55],
         rows=[["400 · 404 · 413", "Malformed request, unknown model or path, or too large", "Fix the request. A retry sends the same mistake."],
               ["401 · 403", "Key invalid or expired, or no access to this model or workspace", "Re-auth or fix access. Don't retry."],
               ["429", "Rate limit. With no retry-after header, suspect a spend cap.", "Back off and honour retry-after. If absent: stop, check limits."],
               ["500 · 529 · timeout", "Server error, overloaded, or no reply in time", "Retry with exponential backoff. The SDK does 2 by default."],
               ["200 + max_tokens or pause_turn", "Cut off by your budget, or a long server-tool turn paused", "Continue: raise max_tokens, or send the turn back as is."],
               ["200 + refusal", "A safety classifier declined; stop_details says why", "Stop and report. The same request gets the same answer."]],
         notes="Exam guide, Debugging and Error Handling (2.6%): error type identification, recovery strategy selection, trace analysis to identify failure modes, and problem origin isolation between the integration layer and model output.\n\nThis is the smallest weighted skill, about one or two items, but it shows up inside questions from other domains too. Start every failure with one question: what kind is it? HTTP error, a 200 with a stop reason that needs handling, a tool that threw, a schema failure, or a valid answer with wrong content.\n\nFive recoveries cover almost everything: retry with backoff (429 with retry-after, 500, 529, timeouts), fix the request (400, 404, 413), re-auth or fix access (401, 403), continue (max_tokens, pause_turn), stop and report (refusal, a 429 with no retry-after, 402 billing). Classify with the SDK's typed exceptions, not by matching message text.\n\nTwo traps. First, a monthly spend cap also returns 429, but with no retry-after; retries keep failing. Second, the SDK already retries connection errors, 408, 409, 429 and 5xx twice with backoff. A custom loop on top multiplies attempts. Tune max_retries instead.\n\nAsk the room: a deploy typo in the model id. What does a retry-everything loop do? (Five identical 404s per request, and a growing queue.) Lab 13 shows it live."),
    dict(kind="tiles", title="Read the trace: six patterns and what they point to",
         sub="Log every step: request-id, model, stop_reason, usage, tool names, inputs and results. Then look for the shape.",
         cols=3, items=[("Same tool, same input, again", "Your tool returns a bare 'error'. Return is_error with what failed and whether a retry can help."),
                        ("Right tool, wrong arguments", "A weak description or schema. Add formats and examples; set strict: true."),
                        ("Wrong tool chosen", "Overlapping or vague tool descriptions. Make each tool's purpose distinct."),
                        ("Quality drops as the run grows", "Context bloat or drift. Clear old tool results, compact, or move side work to a subagent."),
                        ("Cost jumps, cache_read at 0", "Something early in the prefix changes per call: a timestamp, an id, the tool order."),
                        ("Fails sometimes, same input", "Non-determinism. Run it many times and measure a rate, not one result.")],
         notes="A trace is the record of one run: each request, each response, tool calls and results, tokens and timing. Log the request-id on every step: support asks for it, and the SDK exposes it as _request_id on responses and request_id on errors. OpenTelemetry tracing exists if you already run a tracing backend; for a start, structured logs of the usage object and stop_reason per step are enough.\n\nThe skill is to recognise the shape. A loop calling the same tool with the same input means Claude can't tell what went wrong: the error message is the fix. Cost rising with cache_read_input_tokens at zero means a silent cache invalidator (Lab 18). Falling quality on long runs is context, not the model getting tired.\n\nCheck yourself: an agent calls lookup_order five times with the same id and the tool returns only 'error'. Fix? A specific message with is_error: true, such as 'order K-5099 not found; ids look like K-5001'. Claude adapts to a useful error; it can't adapt to a bare one."),
    dict(kind="flow", title="Integration layer or model output? Check the request first.",
         sub="If the model never received the right data, or your code misread its reply, the model is not the suspect.",
         cols=5, rows=3,
         nodes=[("n", "note", "Log per step: request-id, stop_reason, usage, tool inputs and results", 0, 0, 3),
                ("a", "start", "A failing run is reported", 0, 1), ("b", "proc", "Pull the exact request and response", 1, 1),
                ("c", "dec", "Right data in the request?", 2, 1), ("d", "dec", "Reply read correctly?", 3, 1),
                ("e", "ok", "Model output: prompt, examples, effort or model, then an eval", 4, 1),
                ("f", "bad", "Integration: history, trimming, ids", 2, 2), ("g", "bad", "Integration: parsing, content[0], mapping", 3, 2)],
         edges=[("a", "b"), ("b", "c"), ("c", "d", "yes"), ("d", "e", "yes"), ("c", "f", "no"), ("d", "g", "no")],
         notes="This is the distinction the guide names: problem origin isolation between the integration layer and model output. The test is simple: look at the exact request that was sent and the exact handling of what came back.\n\nIntegration symptoms: a 400 'tool_use ids were found without tool_result blocks immediately after' (your history handling); truncated JSON with stop_reason max_tokens (your budget, not the model being bad at JSON); an answer that ignores a document that never reached the request; a blank reply because the code read content[0] and a thinking block came first; batch results mapped by position instead of custom_id; tool input parsed with a regex instead of the parsed dict. Model-output symptoms: the right data was in the request and read back correctly, and the conclusion is still wrong: a customer id in the order_id field, an order id that appears nowhere.\n\nEvals close the loop. The guide's domain name says Eval but weights only debugging, so keep this brief: an eval is a repeatable set of inputs, a grader and a score you compare between versions. Grade by exact match or code where you can, an LLM with a rubric where you must. Turn each production failure into a case. Lab 14 shows six recorded failures, their origin, and the check that would have caught each."),
  ],
  lg=dict(
    summary="Debugging starts by naming the kind of failure. An HTTP error (4xx or 5xx) is about the request or the service. An HTTP 200 can still need handling: stop_reason max_tokens means the reply was cut off by your budget, pause_turn means a long server-tool turn should be continued, and refusal means a safety classifier declined. A tool that throws is your tool layer, and should come back to Claude as a tool_result with is_error: true and a useful message. A valid response with wrong content is a prompt, context or model problem.\n\nEach kind has a recovery that can work. Retry with exponential backoff on 429 (honour retry-after), 500, 529 and timeouts; the SDK already does this twice by default. Fix the request on 400, 404 and 413. Re-authenticate or fix access on 401 and 403. Continue on max_tokens and pause_turn. Stop and report on refusal, and on a 429 with no retry-after, which usually means a spend cap. Classify with the SDK's typed exceptions, never by matching message text.\n\nTo find a failure mode, read the trace: the request-id, model, stop_reason, usage, tool names, inputs and results of every step. Then isolate the origin. If the model never received the right data, or your code misread what came back, the fault is in the integration layer, whatever the answer looks like. Only when both are right is it model output, fixed with the prompt, examples, effort or a different model, and confirmed with an eval: a repeatable set of inputs, a grader and a score you compare between versions.",
    points=["Five recoveries: retry with backoff, fix the request, re-auth, continue, stop and report.",
            "Retry 429 (with retry-after), 500, 529 and timeouts. Never retry 400, 401, 403, 404 or 413.",
            "HTTP 200 is not success until you read stop_reason: max_tokens, pause_turn and refusal each need handling.",
            "A 429 with no retry-after header is likely a spend cap: retries won't help.",
            "Check the exact request and how the reply was read before blaming the model. Then add the case to an eval."],
    traps=[("Wrap every call in a loop that retries any exception five times.", "Retries can't fix 400, 401, 403, 404 or 413, and the SDK already retries 429 and 5xx. Classify first; tune max_retries."),
           ("The JSON came back truncated, so the model is bad at JSON. Rewrite the prompt.", "Check stop_reason: max_tokens means your budget cut it off. Raise max_tokens or use structured outputs.")],
    check=[("A request fails with 400: tool_use ids were found without tool_result blocks immediately after. Prompt or integration?", "Integration. Every tool_use needs a matching tool_result in the next user message."),
           ("Your support bot sends blank replies. The trace shows [thinking, text] and a full answer in the text block. Cause?", "The code reads content[0].text. Join the text blocks instead.")])),
}

RECAP = [
    ("A 404 because of a typo in the model id", "Fail fast and fix the request", "Retry with exponential backoff"),
    ("Repeated 429s with no retry-after header", "Stop and check spend or usage limits", "Keep retrying with longer waits"),
    ("Reply ends mid-sentence on HTTP 200", "Read stop_reason max_tokens; raise the budget or continue", "Rewrite the prompt to be more concise"),
    ("Blank replies; trace shows thinking then text", "Fix the code: join the text blocks", "Raise effort or change the model"),
    ("Right data in the request, wrong conclusion", "Model output: improve prompt or examples, measure with an eval", "Add a retry loop around the call"),
]

LABS = [
    dict(id=13, skill="4.1", slug="error-types-and-recovery", title="Retry what can recover; fix, re-auth or stop the rest", core=True, minutes=15,
         question="Kestrel's ticket summariser retries any exception five times. After a deploy, a typo in the model id makes every request fail, with five attempts per ticket and a growing queue. Some summaries also end mid-sentence on HTTP 200. Which change fixes both?",
         options={"A": "Raise the retry count to 10 with longer exponential backoff, so every request has more time to succeed once the API recovers.",
                  "B": "Retry 429, 500, 529 and timeouts with backoff, fail fast on 400 and 404, and continue a reply that stopped on max_tokens.",
                  "C": "Move the summariser to a larger model, which fails less often and writes complete summaries instead of stopping mid-sentence.",
                  "D": "Catch every exception and return an empty summary, so one bad request never blocks the queue and gaps can be reviewed later."},
         answer="B", why="A 404 fails the same way every time, so retries only add load. The cut-off summaries are HTTP 200 with stop_reason max_tokens: they need more room or a continuation, not a retry.",
         wrong={"A": "Retries the 404 even more and still ignores stop_reason.", "C": "Changes neither cause: a bad model id and a token budget.", "D": "Hides both failures from the people who must fix them."},
         trap="One loop retries every exception and treats any HTTP 200 as success.",
         fix="Classify by status and stop_reason, then retry, fix the request, re-auth, continue or stop.",
         see="Real 404, 400, 401, timeout and max_tokens, plus eight simulated failures, each with its recovery and attempt count.",
         cmds=["uv run lab.py --offline", "uv run lab.py", "uv run lab.py --naive"]),
    dict(id=14, skill="4.1", slug="trace-to-origin", title="Trace six failures to the layer that caused them", core=False, minutes=15,
         question="Kestrel's agent sometimes emails a blank reply. The trace shows HTTP 200, stop_reason end_turn, and content holding a thinking block followed by a text block with a complete answer. What is the most likely cause?",
         options={"A": "The model declined silently and sent empty text; raising the effort level would make it commit to a reply.",
                  "B": "max_tokens is too low, so thinking used up the budget and the reply text was cut off before it started.",
                  "C": "The system prompt never tells the model to always reply to the customer, so it sometimes chooses not to.",
                  "D": "The code reads content[0].text, and in these runs a thinking block came before the text block."},
         answer="D", why="The trace shows the model wrote a full answer, so the fault is in how the code read it. Thinking blocks can come first: join the text blocks instead of reading content[0].",
         wrong={"A": "A decline shows stop_reason refusal, not end_turn.", "B": "A cut-off shows stop_reason max_tokens, not end_turn, and the trace holds a complete answer.", "C": "Edits the prompt for a model that already answered."},
         trap="Every bad result is blamed on the model, so the team keeps editing the prompt.",
         fix="Check what the model received and how the code read the reply; only then treat it as model output, and add an eval case.",
         see="Four integration faults and two model faults traced to their layer, a healthy control, and a live replay graded by the same eval.",
         cmds=["uv run lab.py --offline", "uv run lab.py"]),
]
