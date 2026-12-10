import tally


def solve(ledger, name):
    pos = ledger.find("exhibit", name)
    return -1 if pos is None else pos - 1
