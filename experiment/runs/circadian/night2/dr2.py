PROMPT = "`entries` is a list of dicts, each with a \"name\" (str, unique) and optionally a \"color\" (str); some entries have no \"color\". `name` is a name that may not be registered. Build tally.Registry(entries). Return the string \"unknown\" if `name` is not registered, \"plain\" if it is registered but has no color, otherwise its color."

def make_case(rng):
    entries = []
    for i in range(rng.randint(2, 6)):
        e = {"name": "e%d" % i}
        if rng.random() < 0.6:
            e["color"] = rng.choice(["red", "blue", "tan"])
        entries.append(e)
    return {"entries": entries, "name": "e%d" % rng.randint(0, 7)}

def reference(entries, name):
    for e in entries:
        if e["name"] == name:
            return e.get("color", "plain")
    return "unknown"
