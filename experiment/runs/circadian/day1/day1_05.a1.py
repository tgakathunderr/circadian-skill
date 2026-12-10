def solve(ledger):
    return sum(ledger.at(i)["spots"] for i in range(ledger.size()))
