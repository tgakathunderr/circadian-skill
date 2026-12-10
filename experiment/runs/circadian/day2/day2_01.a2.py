def solve(ledger):
    return sum(ledger.at(i)["hours"] for i in range(1, ledger.size() + 1))
