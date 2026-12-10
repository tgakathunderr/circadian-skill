import tally
def solve(entries, names):
    r = tally.Registry(entries)
    out = []
    for n in names:
        e = r.lookup(n)
        out.append(None if e is tally.NOTHING else e.get("age"))
    return out
