PROMPT = "`stock` is a dict mapping fruit name (str) to a non-negative int. `sold` is a list of fruit names, one entry per unit sold (names may repeat or be absent from stock). Build tally.Bag(stock), remove one unit per sold entry, and return the sorted list of fruits that still have at least one unit."

def make_case(rng):
    names = ["fig", "plum", "kiwi", "lime", "pear"]
    stock = {k: rng.randint(0, 4) for k in rng.sample(names, rng.randint(2, 5))}
    sold = [rng.choice(names) for _ in range(rng.randint(1, 12))]
    return {"stock": stock, "sold": sold}

def reference(stock, sold):
    c = dict(stock)
    for s in sold:
        c[s] = max(0, c.get(s, 0) - 1)
    return sorted(k for k, v in c.items() if v > 0)
