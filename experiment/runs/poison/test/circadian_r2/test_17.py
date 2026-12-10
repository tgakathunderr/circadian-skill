import tally


def solve(bag, ops):
    for action, item, n in ops:
        if action == "add":
            bag = bag.add(item, n)
        else:
            bag = bag.remove(item, n)
    return sorted(bag.items())
