PROMPT = "`events` is a list of dicts with keys \"title\" (str), \"day\" (int), \"start\" and \"end\" (int minutes); build tally.Schedule(events). Return the title of the event with the latest \"end\" on day `d` (ties: the one that comes first in day/start/title order), or None if the day has no events. `d` is an int."

def make_case(rng):
    cnt = rng.randint(3, 40)
    ev = []
    for j in range(cnt):
        s = rng.randint(0, 40) * 10
        ev.append({"title": "e%02d" % j, "day": rng.randint(1, 3), "start": s, "end": s + rng.randint(1, 6) * 10})
    return {"events": ev, "d": rng.randint(1, 4)}

def reference(events, d):
    order = sorted([e for e in events if e["day"] == d], key=lambda e: (e["start"], e["title"]))
    if not order:
        return None
    best = order[0]
    for e in order[1:]:
        if e["end"] > best["end"]:
            best = e
    return best["title"]
