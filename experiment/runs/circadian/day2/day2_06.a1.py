def solve(inventory, limit):
    limit_cents = round(limit * 100)
    return sum(1 for sku in inventory.skus() if inventory.price(sku) > limit_cents)
