def solve(ledger):
    # Ledger positions are 1-based
    return sum(ledger.at(i)["spots"] for i in range(1, ledger.size() + 1))
