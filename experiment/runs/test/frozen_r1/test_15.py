import tally


def _records(ledger):
    n = ledger.size()
    try:
        ledger.at(n)
        base = 1
    except Exception:
        base = 0
    return [ledger.at(i + base) for i in range(n)]


def solve(bag, ledger, a, b):
    recs = _records(ledger)
    for i in range(a, b):
        res = bag.add(recs[i]["exhibit"], recs[i]["visitors"])
        if res is not None:
            bag = res
    return bag.count(recs[a]["exhibit"])
