def solve(ledger):
    return sum(ledger.at(i)["loaves"] for i in range(1, ledger.size() + 1))
