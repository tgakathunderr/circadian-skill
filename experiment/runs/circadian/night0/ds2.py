PROMPT = "`events` is a list of dicts with keys \"title\" (str), \"day\" (int), \"start\" and \"end\" (int minutes); build tally.Schedule(events). Return the total number of minutes (sum of end - start) booked on weekday `d`; `d` is an int."

def make_case(rng):
    n = rng.randint(5, 40)
    ev = []
    for k in range(n):
        s = rng.randint(0, 1000)
        ev.append({"title": "e%d" % k, "day": rng.randint(1, 3), "start": s, "end": s + rng.randint(1, 120)})
    return {"events": ev, "d": rng.randint(1, 3)}

def reference(events, d):
    return sum(e["end"] - e["start"] for e in events if e["day"] == d)
