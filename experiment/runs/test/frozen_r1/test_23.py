import tally
from decimal import Decimal, ROUND_HALF_UP


def solve(inventory, bag, ops):
    for action, item, n in ops:
        if action == "add":
            res = bag.add(item, n)
        else:
            res = bag.remove(item, n)
        if res is not None:
            bag = res
    total = Decimal(0)
    for item in bag.items():
        total += Decimal(bag.count(item)) * Decimal(str(inventory.price(item)))
    return float(total.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))
