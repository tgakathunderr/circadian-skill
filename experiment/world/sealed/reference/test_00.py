def solve(ledger, name):
    p = ledger.find('exhibit', name)
    return -1 if p is None else p - 1
