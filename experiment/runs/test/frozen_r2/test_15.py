import tally


def _records(ledger):
    n = ledger.size()
    try:
        ledger.at(n)
        base = 1
    except Exception:
        base = 0
    return [ledger.at(base + i) for i in range(n)]


def solve(bag, ledger, a, b):
    recs = _records(ledger)
    for rec in recs[a:b]:
        bag = bag.add(rec["exhibit"], rec["visitors"])
    return bag.count(recs[a]["exhibit"])
