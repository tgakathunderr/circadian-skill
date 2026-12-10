def solve(registry, queries):
    return [q for q in queries if not registry.lookup(q)]
