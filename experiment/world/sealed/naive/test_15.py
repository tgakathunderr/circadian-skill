def solve(bag, ledger, a, b):
    for r in ledger.window(a, b):
        bag.add(r['exhibit'], r['visitors'])
    return bag.count(ledger.at(a)['exhibit'])
