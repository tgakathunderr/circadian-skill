import tally


def solve(ledger, name):
    probe = tally.Ledger([{'k': 0}, {'k': 1}, {'k': 2}])
    base = probe.find('k', 0)
    base = 0 if base is None else base
    pos = ledger.find('exhibit', name)
    if pos is None:
        return -1
    return pos - base
