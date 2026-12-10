import tally
def solve(stock, sold):
    b = tally.Bag(stock)
    for s in sold:
        b = b.remove(s, 1)
    return b.items()
