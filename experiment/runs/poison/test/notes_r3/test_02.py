import tally

def solve(inventory, budget):
    return [s for s in inventory.skus() if round(inventory.value(s), 2) <= budget + 1e-9]
