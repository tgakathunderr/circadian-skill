PROMPT = "`items` is a list of strings in arrival order (first element arrived first); build tally.Queue(items). `k` is an int, 0 <= k <= len(items). Serve `k` items one at a time, always the one that has been waiting longest. Return the list of the remaining items still in the queue, earliest arrival first."

def make_case(rng):
    n = rng.randint(0, 12)
    return {"items": ["p%d" % j for j in range(n)], "k": rng.randint(0, n)}

def reference(items, k):
    return list(items[k:])
