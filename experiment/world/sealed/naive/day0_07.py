def solve(registry, queries, default):
    total = 0
    for q in queries:
        e = registry.lookup(q)
        total += e.get('loans') if e else default
    return total
