import tally
from decimal import Decimal


def solve(inventory, budget):
    limit = Decimal(str(budget))
    out = []
    for sku in inventory.skus():
        value = Decimal(inventory.quantity(sku)) * Decimal(str(inventory.price(sku)))
        if value <= limit:
            out.append(sku)
    return out
