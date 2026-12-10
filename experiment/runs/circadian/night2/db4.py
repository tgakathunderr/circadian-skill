PROMPT = "`counts` is a dict mapping item (str) to a non-negative int. `want` is a dict mapping item to a requested int (items may be absent from `counts`). Build tally.Bag(counts). Fulfil the requests one item at a time in the order of `want`: for each item, take min(requested, available) units out of the bag. Return a list [filled, shortfall] where filled is the total units actually taken and shortfall the total units that could not be supplied."

def make_case(rng):
    names = ["oak", "elm", "ash", "yew", "fir"]
    counts = {k: rng.randint(0, 7) for k in rng.sample(names, rng.randint(1, 5))}
    want = {k: rng.randint(1, 9) for k in rng.sample(names, rng.randint(1, 4))}
    return {"counts": counts, "want": want}

def reference(counts, want):
    filled = short = 0
    for k, n in want.items():
        t = min(n, counts.get(k, 0))
        filled += t
        short += n - t
    return [filled, short]
