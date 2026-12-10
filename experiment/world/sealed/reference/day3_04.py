def solve(bag, ops, item):
    for action, it, n in ops:
        if action == "add":
            bag = bag.add(it, n)
        else:
            bag = bag.remove(it, n)
    return bag.count(item)
