def solve(ledger):
    return sum(ledger.at(p)['loaves'] for p in range(1, ledger.size() + 1))
