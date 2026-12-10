import tally
from decimal import Decimal


def solve(inventory, budget):
    limit = Decimal(str(budget))
    result = []
    for sku in inventory.skus():
        value = Decimal(str(inventory.quantity(sku))) * Decimal(str(inventory.price(sku)))
        if value <= limit:
            result.append(sku)
    return result
