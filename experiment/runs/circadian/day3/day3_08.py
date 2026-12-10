import tally

def solve(registry, queries):
    return sum(1 for n in queries if registry.lookup(n) is not tally.NOTHING)
