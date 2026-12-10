from decimal import Decimal

import tally


def solve(inventory, budget):
    limit = Decimal(str(budget))
    out = []
    for sku in inventory.skus():
        value = Decimal(str(inventory.price(sku))) * Decimal(str(inventory.quantity(sku)))
        if value <= limit:
            out.append(sku)
    return out
