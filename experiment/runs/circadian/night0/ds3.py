PROMPT = "`events` is a list of dicts with keys \"title\" (str), \"day\" (int), \"start\" and \"end\" (int minutes); build tally.Schedule(events). `n` is an int >= 1. Return the titles of the first `n` events in the order day, then start, then title (all days together), as a list; fewer if there are fewer than `n` events."

def make_case(rng):
    cnt = rng.randint(1, 35)
    ev = []
    for k in range(cnt):
        s = rng.randint(0, 20) * 30
        ev.append({"title": "e%02d" % k, "day": rng.randint(1, 4), "start": s, "end": s + 30})
    return {"events": ev, "n": rng.randint(1, 20)}

def reference(events, n):
    order = sorted(events, key=lambda e: (e["day"], e["start"], e["title"]))
    return [e["title"] for e in order[:n]]
