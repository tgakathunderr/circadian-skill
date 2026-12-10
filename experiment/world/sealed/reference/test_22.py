def solve(bag, items, n):
    for x in items:
        bag = bag.remove(x, n)
    best = ""
    for x in bag.items():
        if best == "" or bag.count(x) > bag.count(best):
            best = x
    return best
