import tally
def solve(evs, d):
    return len(tally.Schedule(evs).events(day=d))
