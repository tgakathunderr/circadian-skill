PROMPT = "`entries` is a list of dicts, each with a \"name\" (str, unique) and an optional \"parent\" (str, the name of another entry; absent for roots). `start` is a registered name. Build tally.Registry(entries). Return the list of names from `start` up through its parent, grandparent, and so on to the root (start first)."

def make_case(rng):
    n = rng.randint(2, 7)
    entries = [{"name": "t0"}]
    for i in range(1, n):
        entries.append({"name": "t%d" % i, "parent": "t%d" % rng.randint(0, i - 1)})
    rng.shuffle(entries)
    return {"entries": entries, "start": "t%d" % rng.randint(0, n - 1)}

def reference(entries, start):
    d = {e["name"]: e.get("parent") for e in entries}
    out = [start]
    while d[out[-1]] is not None:
        out.append(d[out[-1]])
    return out
