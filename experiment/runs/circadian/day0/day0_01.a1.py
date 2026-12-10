def solve(ledger):
    return sum(ledger.at(i)["loaves"] for i in range(ledger.size()))
