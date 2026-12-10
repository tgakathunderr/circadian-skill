import tally

def solve(rows, target):
    return tally.Ledger(rows).find("id", target)
