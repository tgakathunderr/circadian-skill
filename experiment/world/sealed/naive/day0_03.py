def solve(bag, ops):
    for action, it, n in ops:
        if action == "add":
            bag.add(it, n)
        else:
            bag.remove(it, n)
    return bag.total()
