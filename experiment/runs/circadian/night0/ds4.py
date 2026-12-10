PROMPT = "`events` is a list of dicts with keys \"title\" (str), \"day\" (int), \"start\" and \"end\" (int minutes); build tally.Schedule(events). Return the sorted list of distinct days that have more than `k` events; `k` is an int >= 0."

def make_case(rng):
    cnt = rng.randint(5, 45)
    ev = []
    for j in range(cnt):
        s = rng.randint(0, 40) * 10
        ev.append({"title": "e%d" % j, "day": rng.randint(1, 6), "start": s, "end": s + 10})
    return {"events": ev, "k": rng.randint(0, 9)}

def reference(events, k):
    c = {}
    for e in events:
        c[e["day"]] = c.get(e["day"], 0) + 1
    return sorted(d for d, v in c.items() if v > k)
