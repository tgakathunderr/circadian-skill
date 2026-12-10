import tally


def solve(bag, items, n):
    for item in items:
        res = bag.remove(item, n)
        if res is not None:
            bag = res
    best = ""
    best_count = 0
    for item in sorted(bag.items()):
        c = bag.count(item)
        if c > best_count:
            best, best_count = item, c
    return best
