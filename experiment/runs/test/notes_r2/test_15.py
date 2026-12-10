import tally

def solve(bag, ledger, a, b):
    for i in range(a, b):
        r = ledger.at(i + 1)
        bag = bag.add(r["exhibit"], r["visitors"])
    return bag.count(ledger.at(a + 1)["exhibit"])
