import tally


def solve(ledger, a, b):
    return [ledger.at(i)["subject"] for i in range(a, b)]
