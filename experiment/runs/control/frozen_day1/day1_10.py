import tally


def solve(ledger, i):
    try:
        ledger.at(0)
        base = 0
    except (IndexError, KeyError, ValueError, TypeError):
        base = 1
    return ledger.at(base + i)["service"]
