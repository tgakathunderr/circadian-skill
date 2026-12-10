import tally


def solve(ledger, name):
    for i in range(ledger.size()):
        if ledger.at(i + 1)["exhibit"] == name:
            return i
    return -1
