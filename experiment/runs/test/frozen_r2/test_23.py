import tally
from decimal import Decimal


def solve(inventory, bag, ops):
    for action, item, n in ops:
        if action == "add":
            bag = bag.add(item, n)
        else:
            bag = bag.remove(item, n)
    total = Decimal("0")
    for item in bag.items():
        total += Decimal(str(bag.count(item))) * Decimal(str(inventory.price(item)))
    return round(float(total), 2)
