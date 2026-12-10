import tally


def solve(inventory, bag, ops):
    for action, item, n in ops:
        if action == "add":
            bag = bag.add(item, n)
        else:
            bag = bag.remove(item, n)
    cents = 0
    for it in bag.items():
        cents += bag.count(it) * inventory.price(it)
    return round(cents / 100, 2)
