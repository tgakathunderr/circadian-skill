import tally


def solve(bag, ledger, a, b):
    records = ledger.window(a + 1, b)
    for r in records:
        bag = bag.add(r["exhibit"], r["visitors"])
    return bag.count(records[0]["exhibit"])
