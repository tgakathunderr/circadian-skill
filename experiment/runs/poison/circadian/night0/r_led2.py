import tally
def solve(rows):
    L = tally.Ledger(rows)
    return sum(L.at(i)["v"] for i in range(1, L.size() + 1))
