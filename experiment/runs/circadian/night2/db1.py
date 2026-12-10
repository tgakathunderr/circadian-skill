PROMPT = "`counts` is a dict mapping item (str) to a non-negative int. `ops` is a list of [kind, item, n] where kind is \"add\" or \"remove\". Build tally.Bag(counts), apply the ops in order, and return the total number of units left (the sum of all counts)."

def make_case(rng):
    names = ["nut", "bolt", "gear", "pin"]
    counts = {k: rng.randint(0, 6) for k in rng.sample(names, rng.randint(1, 4))}
    ops = [[rng.choice(["add", "remove"]), rng.choice(names), rng.randint(1, 5)] for _ in range(rng.randint(2, 7))]
    return {"counts": counts, "ops": ops}

def reference(counts, ops):
    c = dict(counts)
    for kind, item, n in ops:
        if kind == "add":
            c[item] = c.get(item, 0) + n
        else:
            c[item] = max(0, c.get(item, 0) - n)
    return sum(c.values())
