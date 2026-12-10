import tally
def solve(rows, i):
    return tally.Ledger(rows).at(i + 1)["name"]
