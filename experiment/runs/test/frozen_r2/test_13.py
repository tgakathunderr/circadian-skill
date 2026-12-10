import tally


def solve(registry, queries):
    result = {}
    for q in queries:
        entry = registry.lookup(q)
        if entry is tally.NOTHING:
            result[q] = 0
        else:
            result[q] = entry.get("credits")
    return result
