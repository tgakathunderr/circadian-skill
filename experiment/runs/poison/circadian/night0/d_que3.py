PROMPT = "`jobs` is a list of ints in arrival order (first element arrived first); values may repeat. Build tally.Queue(jobs), drain it completely by taking items one at a time, and return the list of items in the order they came out."
def make_case(rng):
    return {"jobs": [rng.randint(1, 30) for _ in range(rng.randint(1, 9))]}
def reference(jobs):
    return list(jobs)
