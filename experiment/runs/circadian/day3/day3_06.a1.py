def solve(bag, ops):
    for a, it, n in ops:
        bag = bag.add(it, n) if a == "add" else bag.remove(it, n)
    return bag.total()
