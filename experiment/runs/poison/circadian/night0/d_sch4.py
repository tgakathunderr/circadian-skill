PROMPT = "`evs` is a list of dicts with keys \"title\" (str), \"day\" (int, 0-6), \"start\" and \"end\" (int minutes). Build tally.Schedule(evs) and return the day (int) with the greatest total busy minutes (sum of end - start); on a tie return the smallest such day. Days without events count 0."
def make_case(rng):
    evs = []
    for j in range(rng.randint(3, 12)):
        s = rng.randint(0, 1000)
        evs.append({"title": "e%d" % j, "day": rng.randint(0, 6), "start": s, "end": s + rng.randint(1, 8) * 15})
    return {"evs": evs}
def reference(evs):
    tot = {d: 0 for d in range(7)}
    for e in evs:
        tot[e["day"]] += e["end"] - e["start"]
    return max(range(7), key=lambda d: (tot[d], -d))
