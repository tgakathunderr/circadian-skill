import tally
def solve(items):
    I = tally.Inventory(items)
    return max(I.skus(), key=lambda s: I.value(s))
