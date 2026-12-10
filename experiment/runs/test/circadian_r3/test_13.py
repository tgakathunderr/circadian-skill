import tally


def solve(registry, queries):
    out = {}
    for q in queries:
        entry = registry.lookup(q)
        if entry is tally.NOTHING:
            out[q] = 0
        else:
            out[q] = entry.get("credits")
    return out
