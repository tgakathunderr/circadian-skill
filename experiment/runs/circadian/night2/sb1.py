import tally
def solve(counts, ops):
    b = tally.Bag(counts)
    for kind, item, n in ops:
        b = b.add(item, n) if kind == "add" else b.remove(item, n)
    return b.total()
