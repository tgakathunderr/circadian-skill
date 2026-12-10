import tally


def solve(registry, queries, default):
    total = 0
    for q in queries:
        e = registry.lookup(q)
        total += default if e is tally.NOTHING else e.get("loans")
    return total
