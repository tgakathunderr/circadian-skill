import tally


def solve(inventory, bag, ops):
    for action, item, n in ops:
        if action == "add":
            bag = bag.add(item, n)
        else:
            bag = bag.remove(item, n)
    total = sum(bag.count(s) * inventory.price(s) for s in bag.items())
    return round(total, 2)
