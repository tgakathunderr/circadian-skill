def solve(inventory):
    # tally money is in integer cents
    return round(inventory.total() / 100, 2)
