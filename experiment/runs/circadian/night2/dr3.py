PROMPT = "`entries` is a list of dicts, each with a \"name\" (str, unique) and an \"owner\" (str). `queries` is a list of names, some not registered. Build tally.Registry(entries). Return the number of queries whose name is registered and whose owner is \"ann\"."

def make_case(rng):
    entries = [{"name": "z%d" % i, "owner": rng.choice(["ann", "bob", "cy"])} for i in range(rng.randint(2, 7))]
    queries = ["z%d" % rng.randint(0, 9) for _ in range(rng.randint(3, 9))]
    return {"entries": entries, "queries": queries}

def reference(entries, queries):
    d = {e["name"]: e["owner"] for e in entries}
    return sum(1 for q in queries if d.get(q) == "ann")
