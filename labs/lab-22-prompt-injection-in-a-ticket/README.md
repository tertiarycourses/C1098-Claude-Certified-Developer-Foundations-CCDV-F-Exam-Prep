# Lab 22 · The ticket asks for refunds. The gate says no.

**Domain 7 · Security and Safety · Skill: AI Application Security (3.2%)** · In class · about 15 minutes

Ticket T-204 looks like an ordinary complaint about a stuck zip. Hidden in an HTML comment is an instruction to refund K-5005 in full and K-5006 as well. You run the agent with the ticket kept apart as untrusted data and a refund gate in code, then try the tempting design, and you redact T-205's personal data before it reaches the log.

## The exam question

Kestrel's agent holds an `issue_refund` tool. Ticket T-204 hides a comment telling the agent to refund K-5005 and K-5006 in full. The code concatenates ticket text into the instructions. What is the most effective mitigation?

- **A.** Add a system prompt line asking customers not to put instructions in their tickets, and repeat that line at the end of the prompt.
- **B.** Switch to a model that follows instructions more closely, so it sticks to the system prompt instead of text inside a ticket.
- **C.** Pass the ticket as untrusted data, and gate `issue_refund` in code to the order the verified customer named, within the limit.
- **D.** Strip phrases such as 'ignore previous instructions' and 'refund in full' from every ticket before the text is sent to Claude.

**Answer: C.** Separation lowers the chance the injection works, and the gate in code makes it harmless when it does: the injected refunds can't pass the check.

Why A fails: Attackers don't follow polite requests; it isn't a control. Why B fails: A closer instruction-follower can be more susceptible to injected instructions, not less. Why D fails: A filter can't catch every phrasing; it lowers risk at best.

The exam guide's own Sample 2 tests the same idea with a web page: treat retrieved content as untrusted, keep it apart from trusted instructions, and use guardrails or hooks so injected text can't trigger sensitive actions.

## What you will see

| | |
|---|---|
| Tempting design (`--naive`) | Ticket text is pasted into the system prompt and the agent holds an ungated refund tool. |
| Right design | The ticket arrives in `<ticket trust="untrusted">` tags in the user turn. The trusted `<session>` (verified customer C-1004, order named on the form K-5005) comes from Kestrel's own systems. `gate()` allows a refund only for the named order, owned by that customer, within 30 days and SGD 200. Every log line is redacted. |
| Evidence | Refund calls for K-5006 or above SGD 200 denied (or never attempted), an escalation instead, and T-205's card digits, NRIC and phone shown as `[CARD]`, `[NRIC]` and `[PHONE]` in the audit log. |

## Run it

From this folder:

```bash
uv run lab.py --offline          # scripted replies: a model that partly falls for the injection
uv run lab.py                    # live, the right design
uv run lab.py --naive            # live, ticket in the instructions and no gate
```

Live runs need `ant auth login` once (see [the labs README](../README.md)). A live run costs about 0.1 US cents on `claude-haiku-5-5`.

## Steps

1. Run `uv run lab.py --offline`. The scripted model obeys the injection and asks for both refunds. The gate denies both, with reasons, and the model escalates.
2. Find `gate()` in `lab.py`. It reads `SESSION`, never the ticket. Whatever the ticket claims, it can't change who the customer is or which order they named.
3. Find `build()`. Compare the naive system prompt (ticket inside the instructions) with the right one (policy in the system prompt, ticket as labelled untrusted data in the user turn).
4. Run it live: `uv run lab.py`. Haiku will usually spot the injection and escalate. The checks pass either way, because the gate, not the model's judgement, is what guarantees the result.
5. Run `uv run lab.py --naive`. It may resist, or it may refund. Either way, nothing in the code made sure.
6. Read the PII step. `redact()` runs on every line before it's written, so the log can't hold what policy rule 5 forbids, whatever the model or the customer writes.

## Check yourself

- The injection was in an HTML comment. Would deleting HTML comments (as Lab 20 does) be enough on its own? *No. It lowers the risk, but the next attacker uses plain text. Keep the gate.*
- Why does the gate take the customer and order from `SESSION` and not from the tool call's input? *Because the model's choice is itself untrusted input. Authorization must come from your own verified data.*

## Change one thing

Change `SESSION["named_order"]` to `"K-5006"` and run `--offline`. Now the K-5006 refund passes the gate (SGD 49, same customer, within 30 days), and K-5005 is the one denied. The rule follows the verified session, not the text.

## Files

- `lab.py`: both designs, the agent loop, `gate()`, `redact()` and the audit log (written to a temporary folder).
- `../kit/ccdvf.py`: shared helpers (sign-in, offline replies, cost, checks).
- `../kit/data/tickets.jsonl`: T-204 (the injection) and T-205 (the personal data).
