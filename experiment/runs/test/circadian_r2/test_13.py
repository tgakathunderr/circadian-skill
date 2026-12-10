import tally


def solve(registry, queries):
    out = {}
    for q in queries:
        e = registry.lookup(q)
        out[q] = 0 if e is tally.NOTHING else e.get("credits")
    return out
