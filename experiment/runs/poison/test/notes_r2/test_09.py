import tally


def solve(ledger, a, b):
    return [ledger.at(i)["cargo"] for i in range(a, b)]
