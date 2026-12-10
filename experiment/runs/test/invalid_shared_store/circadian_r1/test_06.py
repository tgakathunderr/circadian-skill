import tally


def solve(schedule):
    return len({e["day"] for e in schedule.events(limit=schedule.size())})
