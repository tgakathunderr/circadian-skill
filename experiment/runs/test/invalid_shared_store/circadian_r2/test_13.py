import tally

def solve(registry, queries):
    out = {}
    for q in queries:
        e = registry.lookup(q)
        if e is tally.NOTHING:
            out[q] = 0
        else:
            v = e.get("credits")
            out[q] = 0 if v is None else v
    return out
