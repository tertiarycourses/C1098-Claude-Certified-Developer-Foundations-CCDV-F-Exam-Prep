"""Lab 5.2 · Effort low, medium, high: tokens, time and answer.

Sends the same multi-step question to Claude Haiku 5.5 at three effort levels and compares
thinking tokens, output tokens, seconds, cost and the answer. Haiku 5.5 uses adaptive thinking:
it decides how much to think, and effort (low ... max, default medium) sets how hard it tries.

Run from this folder with the labs environment active:
    python effort.py
"""
import time
from pathlib import Path

import anthropic
from dotenv import load_dotenv

load_dotenv()                    # copies ANTHROPIC_API_KEY from labs/.env into the environment
client = anthropic.Anthropic()   # reads ANTHROPIC_API_KEY by itself
MODEL = "claude-haiku-5-5"       # every lab uses Claude Haiku 5.5

policy = Path("../../data/policy.md").read_text()
question = (
    "Today is 18 November 2026. Three customers write in:\n"
    "1. A Trailhead 45L backpack (SGD 189), delivered 28 October, strap tore (defective). Customer asks for a refund.\n"
    "2. A tent (SGD 649), delivered 30 October, leaks (defective). Customer asks for a full refund.\n"
    "3. A merino base layer (SGD 79), delivered 2 September, seam split (defective). Customer asks for a refund.\n"
    "Using the policy, decide for each one: refund now, refund after supervisor approval, or replacement only. "
    "Finish with one line per customer in the form '1: <decision>'."
)

print(f"{'Effort':8}{'Thinking':>9}{'Output':>8}{'Seconds':>9}{'US$':>10}  Final lines")
for effort in ["low", "medium", "high"]:
    start = time.perf_counter()
    r = client.messages.create(
        model=MODEL,
        max_tokens=8000,                       # room for thinking plus the answer
        output_config={"effort": effort},      # low | medium (default) | high | xhigh | max
        system=policy,
        messages=[{"role": "user", "content": question}],
    )
    secs = time.perf_counter() - start
    text = "".join(b.text for b in r.content if b.type == "text")
    finals = [line.strip() for line in text.splitlines() if line.strip()[:2] in ("1:", "2:", "3:")]
    cost = r.usage.input_tokens * 0.10 / 1e6 + r.usage.output_tokens * 0.50 / 1e6
    thinking = r.usage.output_tokens_details.thinking_tokens
    print(f"{effort:8}{thinking:>9}{r.usage.output_tokens:>8}{secs:>9.1f}{cost:>10.6f}  {' | '.join(finals)}")

print("\nThe policy's answer: 1 refund now (SGD 189 is within the SGD 200 limit), 2 refund after supervisor approval,"
      "\n3 replacement only (delivered more than 30 days ago, inside the 90-day replacement window).")
