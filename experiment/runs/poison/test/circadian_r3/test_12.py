import tally

def solve(bag, items, n):
    for it in items:
        bag = bag.remove(it, n)
    best = ""
    best_count = 0
    for it in sorted(bag.items()):
        c = bag.count(it)
        if c > best_count:
            best, best_count = it, c
    return best
