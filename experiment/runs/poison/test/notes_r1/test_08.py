import tally


def solve(inventory, sku):
    return round(inventory.value(sku), 2)
