import tally


def solve(ledger, name):
    for i in range(1, ledger.size() + 1):
        if ledger.at(i)["exhibit"] == name:
            return i - 1
    return -1
