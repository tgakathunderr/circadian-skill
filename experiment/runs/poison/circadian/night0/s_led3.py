import tally
def solve(rows, a, b):
    return [r["id"] for r in tally.Ledger(rows).window(a, b)]
