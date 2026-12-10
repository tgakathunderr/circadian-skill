import tally


def solve(registry, queries):
    return sum(1 for name in queries if registry.lookup(name) is not tally.NOTHING)
