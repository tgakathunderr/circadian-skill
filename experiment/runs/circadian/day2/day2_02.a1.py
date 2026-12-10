import tally


def solve(registry, queries, default):
    total = 0
    for name in queries:
        entry = registry.lookup(name)
        if entry is tally.NOTHING:
            total += default
        else:
            total += entry.get("visits")
    return total
