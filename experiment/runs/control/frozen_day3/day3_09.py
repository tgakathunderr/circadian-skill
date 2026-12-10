import tally


def solve(schedule):
    events = schedule.events(limit=schedule.size())
    return sum(e["end"] - e["start"] for e in events)
