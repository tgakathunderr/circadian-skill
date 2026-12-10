import tally


def solve(bag, items, n):
    for item in items:
        bag = bag.remove(item, n)
    best = ""
    best_count = 0
    for item in bag.items():
        c = bag.count(item)
        if c > best_count:
            best, best_count = item, c
    return best
