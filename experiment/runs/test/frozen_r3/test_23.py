from decimal import Decimal, ROUND_HALF_UP

import tally


def solve(inventory, bag, ops):
    for action, item, n in ops:
        if action == "add":
            bag = bag.add(item, n)
        else:
            bag = bag.remove(item, n)
    total = Decimal(0)
    for item in bag.items():
        total += Decimal(bag.count(item)) * Decimal(str(inventory.price(item)))
    return float(total.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP))
