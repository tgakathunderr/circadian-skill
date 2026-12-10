import tally


def solve(ledger, a, b):
    return [ledger.at(i + 1)["subject"] for i in range(a, b)]
