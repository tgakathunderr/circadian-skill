import tally
def solve(rows, i):
    return tally.Ledger(rows).at(i)["name"]
