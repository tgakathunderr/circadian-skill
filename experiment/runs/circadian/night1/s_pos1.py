import tally

def solve(rows, n):
    return tally.Ledger(rows).at(n)["id"]
