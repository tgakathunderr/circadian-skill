import tally


def solve(registry, queries):
    return sum(1 for q in queries if registry.lookup(q) is not tally.NOTHING)
