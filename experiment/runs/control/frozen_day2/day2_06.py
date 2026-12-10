import tally


def solve(inventory, limit):
    return sum(1 for s in inventory.skus() if inventory.price(s) > limit)
