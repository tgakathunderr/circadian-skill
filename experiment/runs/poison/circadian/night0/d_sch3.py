PROMPT = "`evs` is a list of dicts with keys \"title\" (str), \"day\" (int, 0-6), \"start\" and \"end\" (int minutes); titles are unique. `d` is an int in 0..6 and `n` an int >= 1. Build tally.Schedule(evs) and return the titles of the first `n` events on day `d` ordered by start time (ties by title); fewer if the day has fewer."
def make_case(rng):
    evs = []
    for j in range(rng.randint(4, 14)):
        s = rng.randint(0, 20) * 30
        evs.append({"title": "e%02d" % j, "day": rng.randint(0, 3), "start": s, "end": s + 30})
    return {"evs": evs, "d": rng.randint(0, 3), "n": rng.randint(1, 4)}
def reference(evs, d, n):
    sel = sorted((e for e in evs if e["day"] == d), key=lambda e: (e["start"], e["title"]))
    return [e["title"] for e in sel[:n]]
