import tally


def solve(inventory):
    total = sum(inventory.quantity(s) * inventory.price(s) for s in inventory.skus())
    return round(total, 2)
