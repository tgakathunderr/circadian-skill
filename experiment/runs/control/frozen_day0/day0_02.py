import tally


def solve(schedule):
    evs = schedule.events(limit=schedule.size())
    return sum(e["end"] - e["start"] for e in evs)
