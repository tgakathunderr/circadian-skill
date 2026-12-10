import tally


def solve(schedule, d):
    return len(schedule.events(day=d, limit=schedule.size()))
