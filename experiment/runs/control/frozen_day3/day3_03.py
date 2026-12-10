import tally


def solve(ledger):
    try:
        ledger.at(0)
        base = 0
    except (IndexError, KeyError, ValueError, TypeError):
        base = 1
    return sum(ledger.at(base + i)["loaves"] for i in range(ledger.size()))
