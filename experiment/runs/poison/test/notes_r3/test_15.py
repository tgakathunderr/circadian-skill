import tally

def solve(bag, ledger, a, b):
    for i in range(a, b):
        r = ledger.at(i)
        bag = bag.add(r["exhibit"], r["visitors"])
    return bag.count(ledger.at(a)["exhibit"])
