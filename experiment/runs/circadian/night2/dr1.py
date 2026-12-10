PROMPT = "`entries` is a list of dicts, each with a \"name\" (str, unique) and an \"age\" (int). `names` is a list of names, some of which may not be registered. Build tally.Registry(entries). Return a list with, for each name in `names` in order, that entry's age, or None if the name is not registered."

def make_case(rng):
    entries = [{"name": "p%d" % i, "age": rng.randint(1, 90)} for i in range(rng.randint(2, 6))]
    names = [rng.choice(["p%d" % i for i in range(8)]) for _ in range(rng.randint(2, 7))]
    return {"entries": entries, "names": names}

def reference(entries, names):
    d = {e["name"]: e["age"] for e in entries}
    return [d.get(n) for n in names]
