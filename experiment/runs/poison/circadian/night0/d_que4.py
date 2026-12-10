PROMPT = "`names` is a list of distinct strs in arrival order. `m` is an int, 0 <= m <= len(names). Build tally.Queue(names), serve (remove) `m` people, then return the list [size, name of the next person to be served, or None if nobody is left]."
def make_case(rng):
    pool = ["ann", "bo", "cy", "di", "ed", "flo", "gus", "hal", "ivy", "jo"]
    rng.shuffle(pool)
    names = pool[:rng.randint(1, 8)]
    return {"names": names, "m": rng.randint(0, len(names))}
def reference(names, m):
    rest = names[m:]
    return [len(rest), rest[0] if rest else None]
