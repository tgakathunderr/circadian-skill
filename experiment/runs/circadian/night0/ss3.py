import tally

def solve(events, n):
    s = tally.Schedule(events)
    return [e["title"] for e in s.events(limit=n)]
