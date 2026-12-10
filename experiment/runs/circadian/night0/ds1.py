PROMPT = "`events` is a list of dicts with keys \"title\" (str), \"day\" (int), \"start\" and \"end\" (int minutes); build tally.Schedule(events). Return the number of events in total."

def make_case(rng):
    n = rng.randint(0, 30)
    ev = []
    for k in range(n):
        s = rng.randint(0, 1000)
        ev.append({"title": "e%d" % k, "day": rng.randint(1, 5), "start": s, "end": s + rng.randint(1, 120)})
    return {"events": ev}

def reference(events):
    return len(events)
