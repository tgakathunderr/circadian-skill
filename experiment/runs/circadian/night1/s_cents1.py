import tally

def solve(items, threshold):
    inv = tally.Inventory(items)
    cents = sum(inv.value(s) for s in inv.skus() if inv.quantity(s) < threshold)
    return round(cents / 100, 2)
