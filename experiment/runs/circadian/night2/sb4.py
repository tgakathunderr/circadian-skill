import tally
def solve(counts, want):
    bag = tally.Bag(counts)
    filled = short = 0
    for k, n in want.items():
        t = min(n, bag.count(k))
        bag = bag.remove(k, t)
        filled += t
        short += n - t
    return [filled, short]
