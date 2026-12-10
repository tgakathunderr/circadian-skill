import tally

def solve(items):
    inv = tally.Inventory(items)
    best = max(inv.skus(), key=inv.value)
    return [best, round(inv.value(best) / 100, 2)]
