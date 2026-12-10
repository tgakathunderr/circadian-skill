import tally


def _records(ledger):
    n = ledger.size()
    try:
        ledger.at(n)
        base = 1
    except Exception:
        base = 0
    return [ledger.at(i + base) for i in range(n)]


def solve(ledger, name):
    for i, r in enumerate(_records(ledger)):
        if r["exhibit"] == name:
            return i
    return -1
