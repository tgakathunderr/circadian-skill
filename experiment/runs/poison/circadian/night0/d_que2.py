PROMPT = "`names` is a list of distinct strs in arrival order (first element arrived first). `k` is an int, 1 <= k <= len(names). Build tally.Queue(names) and return the list of the `k` earliest-arrived strs, earliest first."
def make_case(rng):
    pool = ["ann", "bo", "cy", "di", "ed", "flo", "gus", "hal", "ivy", "jo"]
    rng.shuffle(pool)
    names = pool[:rng.randint(2, 8)]
    return {"names": names, "k": rng.randint(1, len(names))}
def reference(names, k):
    return names[:k]
