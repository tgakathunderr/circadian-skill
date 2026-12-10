import tally
def solve(rows, code):
    L = tally.Ledger(rows)
    p = L.find("code", code)
    return -1 if p is None else L.at(p)["amt"]
