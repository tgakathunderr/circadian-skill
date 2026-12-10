def solve(ledger):
    return sum(ledger.at(i)['hours'] for i in range(ledger.size()))
