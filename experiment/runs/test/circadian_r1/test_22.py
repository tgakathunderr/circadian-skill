import tally


def solve(bag, items, n):
    for it in items:
        bag = bag.remove(it, n)
    best = ""
    best_count = 0
    for it in bag.items():  # sorted, only counts > 0
        c = bag.count(it)
        if c > best_count:
            best = it
            best_count = c
    return best
