def solve(inventory, bag, ops):
    for action, it, n in ops:
        if action == "add":
            bag = bag.add(it, n)
        else:
            bag = bag.remove(it, n)
    return round(sum(bag.count(s) * inventory.price(s) for s in bag.items()) / 100, 2)
