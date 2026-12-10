PROMPT = "`items` is a list of strings in arrival order (first element arrived first); build tally.Queue(items). `name` is a str. Return how many people arrived before the first occurrence of `name` in the arrival order (0 if it arrived first), or -1 if `name` is not present. Each person is served and removed when you look; the queue may be emptied."

def make_case(rng):
    items = ["z%d" % rng.randint(0, 8) for _ in range(rng.randint(0, 10))]
    return {"items": items, "name": "z%d" % rng.randint(0, 9)}

def reference(items, name):
    return items.index(name) if name in items else -1
