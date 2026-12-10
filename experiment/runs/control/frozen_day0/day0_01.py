import tally

def _all(ledger):
    n = ledger.size()
    try:
        ledger.at(n)
        base = 1
    except Exception:
        base = 0
    return [ledger.at(p) for p in range(base, base + n)], base


def solve(ledger):
    recs, _ = _all(ledger)
    return sum(r["loaves"] for r in recs)
