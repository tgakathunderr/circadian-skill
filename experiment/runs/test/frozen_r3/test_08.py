from decimal import Decimal, ROUND_HALF_UP

import tally


def solve(inventory, sku):
    value = Decimal(str(inventory.price(sku))) * Decimal(str(inventory.quantity(sku)))
    return float(value.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP))
