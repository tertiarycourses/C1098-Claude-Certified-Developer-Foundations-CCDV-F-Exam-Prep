---
name: refund-check
description: Check a Kestrel refund request for one order id (like K-5003) against the refund policy and say whether an agent may refund it. Use when asked to check, review or summarise a refund.
---
# Refund check

1. Read `data/orders.json` and find the order id you were given.
2. Read `reference/policy-limits.md` in this skill's folder for the limits.
3. Reply with exactly three lines and nothing else:

Order: <id> <item>
Amount: SGD <amount>
Decision: <agent may refund | needs supervisor | not eligible> (rule <n>)
