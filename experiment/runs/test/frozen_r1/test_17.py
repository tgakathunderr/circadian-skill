import tally


def solve(bag, ops):
    for action, item, n in ops:
        if action == "add":
            res = bag.add(item, n)
        else:
            res = bag.remove(item, n)
        if res is not None:
            bag = res
    return sorted(i for i in bag.items() if bag.count(i) > 0)
