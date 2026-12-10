import tally


def solve(bag, ledger, a, b):
    for r in ledger.window(a + 1, b):
        bag = bag.add(r["exhibit"], r["visitors"])
    return bag.count(ledger.at(a + 1)["exhibit"])
