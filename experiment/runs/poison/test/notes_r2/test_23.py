import tally


def solve(inventory, bag, ops):
    for action, item, n in ops:
        if action == "add":
            bag = bag.add(item, n)
        else:
            bag = bag.remove(item, n)
    total_cents = 0
    for item in bag.items():
        total_cents += bag.count(item) * round(inventory.price(item) * 100)
    return round(total_cents / 100, 2)
