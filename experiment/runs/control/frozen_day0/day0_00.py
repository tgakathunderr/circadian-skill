import tally

def _apply(bag, ops):
    for action, name, n in ops:
        try:
            nb = bag.add(name, n) if action == "add" else bag.remove(name, n)
        except KeyError:
            continue
        if nb is not None:
            bag = nb
    return bag


def solve(bag, ops, item):
    return _apply(bag, ops).count(item)
