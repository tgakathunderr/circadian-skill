import tally

def solve(items):
    inv = tally.Inventory(items)
    units = sum(inv.quantity(s) for s in inv.skus())
    return round(inv.total() / units / 100, 2)
