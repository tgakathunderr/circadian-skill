import tally


def solve(bag, ledger, a, b):
    recs = ledger.window(a + 1, b)
    for r in recs:
        bag = bag.add(r["exhibit"], r["visitors"])
    return bag.count(recs[0]["exhibit"])
