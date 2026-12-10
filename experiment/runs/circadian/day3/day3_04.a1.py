def solve(bag, ops, item):
    for a, it, n in ops:
        bag = bag.add(it, n) if a == "add" else bag.remove(it, n)
    return bag.count(item)
