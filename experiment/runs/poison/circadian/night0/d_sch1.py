PROMPT = "`evs` is a list of dicts with keys \"title\" (str), \"day\" (int, 0-6), \"start\" and \"end\" (int minutes). `d` is an int in 0..6. Build tally.Schedule(evs) and return how many events fall on day `d`."
def make_case(rng):
    evs = []
    for j in range(rng.randint(3, 12)):
        s = rng.randint(0, 1000)
        evs.append({"title": "e%d" % j, "day": rng.randint(0, 6), "start": s, "end": s + rng.randint(10, 120)})
    return {"evs": evs, "d": rng.randint(0, 6)}
def reference(evs, d):
    return sum(1 for e in evs if e["day"] == d)
