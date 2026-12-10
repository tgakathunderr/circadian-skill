PROMPT = "`evs` is a list of dicts with keys \"title\" (str), \"day\" (int, 0-6), \"start\" and \"end\" (int minutes). Build tally.Schedule(evs) and return the total of (end - start) over all events."
def make_case(rng):
    evs = []
    for j in range(rng.randint(3, 12)):
        s = rng.randint(0, 1000)
        evs.append({"title": "e%d" % j, "day": rng.randint(0, 6), "start": s, "end": s + rng.randint(10, 120)})
    return {"evs": evs}
def reference(evs):
    return sum(e["end"] - e["start"] for e in evs)
