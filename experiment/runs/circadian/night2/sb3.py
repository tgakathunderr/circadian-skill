import tally
def solve(a, b):
    bag = tally.Bag(a)
    for k, v in b.items():
        bag = bag.add(k, v)
    return {k: bag.count(k) for k in bag.items()}
