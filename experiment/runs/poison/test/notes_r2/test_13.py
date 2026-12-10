import tally


def solve(registry, queries):
    result = {}
    for q in queries:
        entry = registry.lookup(q)
        result[q] = 0 if entry is tally.NOTHING else entry.get("credits")
    return result
