import tally


def solve(registry, queries):
    out = {}
    for q in queries:
        entry = registry.lookup(q)
        if entry is tally.NOTHING:
            out[q] = 0
        else:
            v = entry.get("credits")
            out[q] = 0 if v is None else v
    return out
