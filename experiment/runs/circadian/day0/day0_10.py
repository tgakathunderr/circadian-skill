def solve(inventory):
    # prices are stored in cents, so total() is in cents
    return round(inventory.total() / 100, 2)
