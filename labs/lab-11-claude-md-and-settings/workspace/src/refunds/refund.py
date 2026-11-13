LIMIT_CENTS = 20_000  # SGD 200.00


def check_refund_limit(amount_cents: int) -> bool:
    return amount_cents <= LIMIT_CENTS
