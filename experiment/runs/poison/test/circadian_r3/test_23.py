import tally

def solve(inventory, bag, ops):
    for action, item, n in ops:
        bag = bag.add(item, n) if action == 'add' else bag.remove(item, n)
    cents = sum(bag.count(i) * inventory.price(i) for i in bag.items())
    return round(cents / 100, 2)
