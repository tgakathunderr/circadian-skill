PROMPT = "`names` is a list of strs in arrival order (first element arrived first). `extra` is a list of strs arriving afterwards in order. Build tally.Queue(names), push each of `extra`, then return the str that arrived earliest among all."
def make_case(rng):
    pool = ["ann", "bo", "cy", "di", "ed", "flo", "gus", "hal", "ivy", "jo"]
    rng.shuffle(pool)
    return {"names": pool[:rng.randint(1, 4)], "extra": pool[4:4 + rng.randint(0, 4)]}
def reference(names, extra):
    return (names + extra)[0]
