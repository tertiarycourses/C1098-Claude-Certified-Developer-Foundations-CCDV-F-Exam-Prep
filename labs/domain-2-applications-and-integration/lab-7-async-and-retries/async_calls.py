"""Lab 2.7 · Ten tickets at once, retries on, one refund only.

Part 1: label 10 tickets concurrently with AsyncAnthropic, at most 3 calls in flight.
Part 2: a refund whose first response is lost. The worker retries; the idempotency key
        makes sure the payments service refunds once.

Run from this folder with the labs environment active:
    python async_calls.py            # the safe design
    python async_calls.py --no-key   # retry the refund without an idempotency key
"""
import argparse
import asyncio
import json
import time
from pathlib import Path

import anthropic
from dotenv import load_dotenv

load_dotenv()
MODEL = "claude-haiku-5-5"
# The SDK retries connection errors, 408, 409, 429 and 5xx (including 529 overloaded) with backoff.
# 400, 401, 403 and 404 are never retried: the same request would fail the same way.
client = anthropic.AsyncAnthropic(max_retries=3)
LIMIT = asyncio.Semaphore(3)                       # never more than 3 requests in flight
in_flight = peak = 0
used = {"in": 0, "out": 0}


async def label(ticket):
    global in_flight, peak
    async with LIMIT:
        in_flight += 1
        peak = max(peak, in_flight)
        start = time.perf_counter()
        try:
            r = await client.messages.create(
                model=MODEL, max_tokens=1024, output_config={"effort": "low"},
                system="You label Kestrel support tickets. Answer with exactly one word from this list and nothing else: "
                       "refund, delivery, shipping, exchange, cancellation, product, account, other.",
                messages=[{"role": "user", "content": ticket["body"]}],
            )
        finally:
            in_flight -= 1
        used["in"] += r.usage.input_tokens
        used["out"] += r.usage.output_tokens
        word = "".join(b.text for b in r.content if b.type == "text").strip().split()[0].strip(".").lower()
        return ticket["id"], word, time.perf_counter() - start


class PaymentsService:
    """A stand-in payments API. The FIRST response is lost on the network after the refund is written."""

    def __init__(self):
        self.refunds, self.seen, self.calls = [], {}, 0

    async def refund(self, order_id, amount, idempotency_key=None):
        self.calls += 1
        if idempotency_key and idempotency_key in self.seen:
            return self.seen[idempotency_key]           # same key: return the first result, change nothing
        self.refunds.append((order_id, amount))         # the refund is written...
        result = {"refund_id": f"RF-{len(self.refunds):03d}", "order_id": order_id, "amount": amount}
        if idempotency_key:
            self.seen[idempotency_key] = result
        if self.calls == 1:
            raise TimeoutError("response lost after the refund was written")   # ...but the caller never hears back
        return result


async def refund_with_retries(pay, order_id, amount, key):
    for attempt in range(1, 4):
        try:
            result = await pay.refund(order_id, amount, idempotency_key=key)
            print(f"  attempt {attempt}: OK {result}")
            return result
        except TimeoutError as e:
            print(f"  attempt {attempt}: timed out ({e}); retrying after {0.5 * attempt:.1f} s")
            await asyncio.sleep(0.5 * attempt)


async def main(use_key):
    tickets = [json.loads(line) for line in Path("../../data/tickets.jsonl").read_text().splitlines()][:10]
    print("Part 1 · 10 tickets, at most 3 in flight")
    start = time.perf_counter()
    results = await asyncio.gather(*(label(t) for t in tickets))
    wall = time.perf_counter() - start
    for tid, word, secs in results:
        print(f"  {tid}  {word:12} {secs:5.2f} s")
    print(f"  wall clock {wall:.2f} s vs {sum(s for _, _, s in results):.2f} s if run one by one · peak in flight: {peak}")

    print(f"\nPart 2 · refund SGD 189 on K-5001, {'with' if use_key else 'WITHOUT'} an idempotency key")
    pay = PaymentsService()
    key = "refund:T-201:K-5001" if use_key else None    # built from the ticket and order: the same on every attempt
    await refund_with_retries(pay, "K-5001", 189.0, key)
    print(f"  refunds actually written: {len(pay.refunds)} {pay.refunds}")
    print("  Check:", "PASS - one refund despite the retry" if len(pay.refunds) == 1 else "FAIL - the customer was refunded twice")
    print(f"\nCost of part 1: about US${used['in'] * 0.10 / 1e6 + used['out'] * 0.50 / 1e6:.6f}")


ap = argparse.ArgumentParser()
ap.add_argument("--no-key", action="store_true", help="retry the refund without an idempotency key")
asyncio.run(main(not ap.parse_args().no_key))
