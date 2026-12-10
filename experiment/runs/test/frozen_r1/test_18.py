import tally


def _records(ledger):
    n = ledger.size()
    try:
        ledger.at(n)
        base = 1
    except Exception:
        base = 0
    return [ledger.at(i + base) for i in range(n)]


def solve(ledger, registry):
    return [i for i, r in enumerate(_records(ledger))
            if registry.lookup(r["cargo"]) is tally.NOTHING]
