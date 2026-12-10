import tally
def solve(evs):
    S = tally.Schedule(evs)
    return sum(e["end"] - e["start"] for e in S.events(limit=S.size()))
