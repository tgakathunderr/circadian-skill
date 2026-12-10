import tally
def solve(entries, name):
    e = tally.Registry(entries).lookup(name)
    if e is tally.NOTHING:
        return "unknown"
    c = e.get("color")
    return "plain" if c is None else c
