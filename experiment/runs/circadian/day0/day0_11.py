def solve(inventory, limit):
    # prices are stored in cents
    limit_cents = round(limit * 100)
    return sum(1 for s in inventory.skus() if inventory.price(s) > limit_cents)
