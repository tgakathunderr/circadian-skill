import tally


def solve(registry, queries):
    return [q for q in queries if registry.lookup(q) is tally.NOTHING]
