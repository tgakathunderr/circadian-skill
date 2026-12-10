import tally


def solve(registry, queries, default):
    total = 0
    for q in queries:
        entry = registry.lookup(q)
        if entry is tally.NOTHING:
            total += default
        else:
            total += entry.get("visits")
    return total
