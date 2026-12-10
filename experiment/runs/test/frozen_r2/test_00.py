import tally


def _records(ledger):
    n = ledger.size()
    try:
        ledger.at(n)
        base = 1
    except Exception:
        base = 0
    return [ledger.at(base + i) for i in range(n)]


def solve(ledger, name):
    for i, rec in enumerate(_records(ledger)):
        if rec["exhibit"] == name:
            return i
    return -1
