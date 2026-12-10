PROMPT = "`items` is a list of strings in arrival order (first element arrived first); build tally.Queue(items). Return the list of all items in the order they arrived (earliest first)."

def make_case(rng):
    return {"items": ["x%d" % rng.randint(0, 99) for _ in range(rng.randint(0, 12))]}

def reference(items):
    return list(items)
