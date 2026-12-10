import tally
def solve(items):
    return round(tally.Inventory(items).total() / 100, 2)
