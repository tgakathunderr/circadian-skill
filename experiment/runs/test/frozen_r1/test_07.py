import tally


def _records(ledger):
    n = ledger.size()
    try:
        ledger.at(n)
        base = 1
    except Exception:
        base = 0
    return [ledger.at(i + base) for i in range(n)]


def solve(ledger, a, b):
    recs = _records(ledger)
    return [recs[i]["subject"] for i in range(a, b)]
