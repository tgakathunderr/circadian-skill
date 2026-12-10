import tally
def solve(items, limit):
    I = tally.Inventory(items)
    return sum(1 for s in I.skus() if I.price(s) / 100 > limit)
