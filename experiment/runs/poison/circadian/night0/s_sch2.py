import tally
def solve(evs):
    return sum(e["end"] - e["start"] for e in tally.Schedule(evs).events())
