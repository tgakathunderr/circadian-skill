import tally


def _records(ledger):
    n = ledger.size()
    try:
        ledger.at(n)
        base = 1
    except Exception:
        base = 0
    return [ledger.at(base + i) for i in range(n)]


def solve(ledger, registry):
    return [i for i, rec in enumerate(_records(ledger))
            if registry.lookup(rec["cargo"]) is tally.NOTHING]
