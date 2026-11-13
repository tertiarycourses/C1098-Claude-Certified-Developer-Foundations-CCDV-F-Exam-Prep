---
paths:
  - "src/refunds/**"
---
# Refund code rules

- Every refund path calls `check_refund_limit()` before it moves money.
