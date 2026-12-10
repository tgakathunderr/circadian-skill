import tally
from decimal import Decimal, ROUND_HALF_UP


def solve(inventory, sku):
    value = Decimal(inventory.quantity(sku)) * Decimal(str(inventory.price(sku)))
    return float(value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))
