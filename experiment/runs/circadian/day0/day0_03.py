def solve(bag, ops):
    for action, name, n in ops:
        if action == "add":
            bag = bag.add(name, n)
        else:
            bag = bag.remove(name, n)
    return bag.total()
