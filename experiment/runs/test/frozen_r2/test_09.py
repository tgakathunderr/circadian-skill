import tally


def _records(ledger):
    n = ledger.size()
    try:
        ledger.at(n)
        base = 1
    except Exception:
        base = 0
    return [ledger.at(base + i) for i in range(n)]


def solve(ledger, a, b):
    return [rec["cargo"] for rec in _records(ledger)[a:b]]
