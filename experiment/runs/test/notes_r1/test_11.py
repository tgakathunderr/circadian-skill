import tally


def solve(inventory, budget):
    limit = round(budget * 100)
    return [s for s in inventory.skus() if inventory.value(s) <= limit]
