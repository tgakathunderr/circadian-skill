def solve(inventory, budget):
    return [s for s in inventory.skus() if inventory.value(s) / 100 <= budget]
