import tally

def solve(bag, ops):
    for action, item, n in ops:
        bag = bag.add(item, n) if action == 'add' else bag.remove(item, n)
    return sorted(bag.items())
