import tally


def solve(schedule):
    evs = schedule.events(limit=schedule.size())
    return len({e["day"] for e in evs})
