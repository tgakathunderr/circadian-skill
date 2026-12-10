import tally

def solve(inventory, bag, ops):
    for action, item, n in ops:
        if action == "add":
            bag = bag.add(item, n)
        else:
            bag = bag.remove(item, n)
    total = sum(bag.count(i) * inventory.price(i) for i in bag.items())
    return round(total, 2)
