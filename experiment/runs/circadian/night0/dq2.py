PROMPT = "`items` is a list of strings in arrival order (first element arrived first); build tally.Queue(items). `more` is a list of strings arriving afterwards in that order. Add them all to the queue, then return the item that arrived earliest overall, and the item that arrived most recently, as [earliest, latest]. The lists are never both empty."

def make_case(rng):
    a = ["x%d" % rng.randint(0, 99) for _ in range(rng.randint(0, 6))]
    b = ["y%d" % rng.randint(0, 99) for _ in range(rng.randint(0, 6))]
    if not a and not b:
        a = ["x1"]
    return {"items": a, "more": b}

def reference(items, more):
    allv = items + more
    return [allv[0], allv[-1]]
