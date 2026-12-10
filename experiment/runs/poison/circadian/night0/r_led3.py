import tally
def solve(rows, a, b):
    if a >= b:
        return []
    return [r["id"] for r in tally.Ledger(rows).window(a + 1, b)]
