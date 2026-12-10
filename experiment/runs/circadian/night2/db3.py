PROMPT = "`a` and `b` are dicts mapping item (str) to a non-negative int. Build tally.Bag(a) and merge `b` into it by adding each item of `b` with its count. Return a dict mapping each item with a positive merged count to that count."

def make_case(rng):
    names = ["red", "green", "blue", "gold", "ash"]
    a = {k: rng.randint(0, 5) for k in rng.sample(names, rng.randint(1, 4))}
    b = {k: rng.randint(0, 5) for k in rng.sample(names, rng.randint(1, 4))}
    return {"a": a, "b": b}

def reference(a, b):
    c = dict(a)
    for k, v in b.items():
        c[k] = c.get(k, 0) + v
    return {k: v for k, v in c.items() if v > 0}
