import tally

def solve(registry, queries, default):
    total = 0
    for n in queries:
        e = registry.lookup(n)
        total += default if e is tally.NOTHING else e.get("loans")
    return total
