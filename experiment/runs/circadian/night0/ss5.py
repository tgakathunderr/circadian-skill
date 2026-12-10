import tally

def solve(events, d):
    s = tally.Schedule(events)
    best = None
    for e in s.events(day=d):
        if best is None or e["end"] > best["end"]:
            best = e
    return None if best is None else best["title"]
