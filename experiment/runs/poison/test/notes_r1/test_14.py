import tally


def solve(schedule, d):
    return schedule.events(day=d)[-1]["title"]
