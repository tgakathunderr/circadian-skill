import tally
def solve(entries, start):
    r = tally.Registry(entries)
    out = [start]
    p = r.lookup(start).get("parent")
    while p is not None:
        out.append(p)
        p = r.lookup(p).get("parent")
    return out
