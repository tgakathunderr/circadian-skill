import tally


def solve(ledger, a, b):
    return [r["cargo"] for r in ledger.window(a + 1, b)]
