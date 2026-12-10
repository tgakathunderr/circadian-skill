import tally


def solve(bag, ledger, a, b):
    for i in range(a, b):
        rec = ledger.at(i + 1)
        bag = bag.add(rec["exhibit"], rec["visitors"])
    return bag.count(ledger.at(a + 1)["exhibit"])
