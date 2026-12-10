import tally

def _all(ledger):
    n = ledger.size()
    try:
        ledger.at(n)
        base = 1
    except Exception:
        base = 0
    return [ledger.at(p) for p in range(base, base + n)], base


def solve(ledger, i):
    recs, _ = _all(ledger)
    return recs[i]["plant"]
