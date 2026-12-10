import tally

def solve(events, k):
    s = tally.Schedule(events)
    counts = {}
    for e in s.events(limit=s.size()):
        counts[e["day"]] = counts.get(e["day"], 0) + 1
    return sorted(d for d, c in counts.items() if c > k)
