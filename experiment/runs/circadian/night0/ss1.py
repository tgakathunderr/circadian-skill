import tally

def solve(events):
    return tally.Schedule(events).size()
