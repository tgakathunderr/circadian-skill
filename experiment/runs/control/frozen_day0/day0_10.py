import tally
from decimal import Decimal


def solve(inventory):
    total = Decimal(0)
    for s in inventory.skus():
        total += inventory.quantity(s) * Decimal(str(inventory.price(s)))
    return round(float(total), 2)
