def solve(inventory, limit):
    lim = round(limit * 100)
    return sum(1 for s in inventory.skus() if inventory.price(s) > lim)
