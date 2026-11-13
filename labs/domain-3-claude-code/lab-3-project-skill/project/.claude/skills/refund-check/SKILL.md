---
name: refund-check
description: Decide whether a Kestrel Outfitters order can be refunded by a support agent. Use when someone asks if an order can be refunded, or who must approve a refund.
---

# Refund check

1. Read `data/orders.json` and find the order. Read `data/policy.md`.
2. Today is 13 November 2026. Work out the days since delivery.
3. Answer with this table and nothing before it:

| Order | Item | Amount (SGD) | Days since delivery | Within 30 days? | Under SGD 200? | Verdict |
|---|---|---|---|---|---|---|

4. Verdict is one of: `Agent may refund`, `Supervisor must approve`, `Not refundable`.
5. Under the table, one line naming the policy rules you used, for example "Rules 1 and 2".
