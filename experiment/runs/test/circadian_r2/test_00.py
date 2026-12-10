import tally


def solve(ledger, name):
    pos = ledger.find("exhibit", name)
    if pos is None:
        return -1
    return pos - 1
