import tally

def solve(events, d):
    s = tally.Schedule(events)
    return sum(e["end"] - e["start"] for e in s.events(day=d, limit=s.size()))
