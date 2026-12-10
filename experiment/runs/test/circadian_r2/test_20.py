import tally


def solve(schedule, d):
    evs = schedule.events(day=d, limit=schedule.size())
    return evs[-1]["title"]
