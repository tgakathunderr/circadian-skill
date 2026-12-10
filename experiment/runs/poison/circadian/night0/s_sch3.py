import tally
def solve(evs, d, n):
    return [e["title"] for e in tally.Schedule(evs).events(day=d, limit=n)]
