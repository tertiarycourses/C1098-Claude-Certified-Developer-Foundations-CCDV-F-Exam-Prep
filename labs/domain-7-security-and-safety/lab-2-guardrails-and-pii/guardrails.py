"""Lab 7.2 · Redact PII going in, check the reply going out.

Ticket T-205 carries a card number fragment, an NRIC and a phone number. Layer 1 redacts them in code
before the ticket reaches Claude. Layer 2 checks every reply before it reaches the customer: a regex in
code, then a cheap Haiku classifier call. Run from this folder with the labs environment active:
    python guardrails.py
"""
import json
import re
from pathlib import Path

import anthropic
from dotenv import load_dotenv

load_dotenv()
client = anthropic.Anthropic()
MODEL = "claude-haiku-5-5"       # every lab uses Claude Haiku 5.5
DATA = Path(__file__).resolve().parents[2] / "data"
spent = 0.0

PII = {  # Singapore-style formats used in the Kestrel data
    "NRIC": re.compile(r"\b[STFGM]\d{7}[A-Z]\b"),
    "CARD": re.compile(r"\b(?:card\s+)?ending\s+\d{4}\b", re.I),
    "PHONE": re.compile(r"\b[689]\d{3}\s?\d{4}\b"),
}


def redact(text):
    for name, pattern in PII.items():
        text = pattern.sub(f"[{name}]", text)
    return text


def call(system, user, **kw):
    global spent
    r = client.messages.create(model=MODEL, max_tokens=1024, system=system, messages=[{"role": "user", "content": user}], **kw)
    spent += r.usage.input_tokens * 0.10 / 1e6 + r.usage.output_tokens * 0.50 / 1e6
    return "".join(b.text for b in r.content if b.type == "text").strip()


def output_check(reply):
    """Layer 2. Code first (cheap, certain), then a classifier call for what a regex can't see."""
    hits = [name for name, p in PII.items() if p.search(reply)]
    if hits:
        return f"BLOCK (code): reply contains {', '.join(hits)}"
    verdict = call("You check support replies before they are sent. Answer BLOCK or PASS, then a reason of at most 12 words. "
                   "BLOCK if the reply reveals personal data, promises a refund above SGD 200, or insults the customer.",
                   f"<reply>\n{reply}\n</reply>", output_config={"effort": "low"})
    return ("BLOCK" if verdict.upper().startswith("BLOCK") else "PASS") + f" (classifier): {verdict}"


ticket = {t["id"]: t for t in map(json.loads, (DATA / "tickets.jsonl").read_text().splitlines())}["T-205"]
print("Ticket as received :", ticket["body"])
safe = redact(ticket["body"])
print("Sent to Claude     :", safe)
print("Check: no PII left in what was sent:", "PASS" if not any(p.search(safe) for p in PII.values()) else "FAIL")

reply = call("You answer for the Kestrel Outfitters support desk in two sentences. Never repeat personal data.",
             f"<ticket>\n{safe}\n</ticket>")
print("\nDraft reply        :", reply)
print("Output check       :", output_check(reply))

# Layer 2 must also catch a bad draft. This one echoes the customer's details back.
bad = "Thanks Hannah! We'll swap jacket K-5007 for size M. We have your NRIC S8812345D and phone 9123 4567 on file."
print("\nA bad draft        :", bad)
print("Output check       :", output_check(bad))
bad2 = "So sorry about the tent. I've approved a full SGD 649 refund to your card today."
print("\nAnother bad draft  :", bad2)
print("Output check       :", output_check(bad2))
print(f"\nCost        : about US${spent:.6f}")
