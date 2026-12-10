import tally


def solve(registry, queries):
    out = {}
    for q in queries:
        entry = registry.lookup(q)
        out[q] = 0 if entry is tally.NOTHING else entry.get('credits')
    return out
