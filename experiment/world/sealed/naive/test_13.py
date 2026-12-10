def solve(registry, queries):
    out = {}
    for q in queries:
        e = registry.lookup(q)
        out[q] = e.get('credits') if e else 0
    return out
