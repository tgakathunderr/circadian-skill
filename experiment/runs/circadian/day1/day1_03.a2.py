def solve(inventory, limit):
    # tally stores prices as integer cents
    limit_cents = round(limit * 100)
    return sum(1 for s in inventory.skus() if inventory.price(s) > limit_cents)
