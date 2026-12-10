import tally

def solve(bag, items, n):
    for it in items:
        bag = bag.remove(it, n)
    best = ""
    best_c = 0
    for it in bag.items():
        c = bag.count(it)
        if c > best_c:
            best, best_c = it, c
    return best
