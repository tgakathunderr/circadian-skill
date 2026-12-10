import tally
from decimal import Decimal


def solve(inventory, sku):
    value = Decimal(str(inventory.quantity(sku))) * Decimal(str(inventory.price(sku)))
    return round(float(value), 2)
