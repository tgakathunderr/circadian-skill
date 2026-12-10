import tally

def solve(rows, a, b):
    return sum(r["score"] for r in tally.Ledger(rows).window(a, b))
