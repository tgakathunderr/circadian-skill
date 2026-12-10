import tally
def solve(entries, queries):
    r = tally.Registry(entries)
    return sum(1 for q in queries if r.lookup(q).get("owner") == "ann")
