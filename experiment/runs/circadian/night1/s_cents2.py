import tally

def solve(items, budget):
    inv = tally.Inventory(items)
    b = round(budget * 100)
    return sorted(s for s in inv.skus() if inv.price(s) <= b)
