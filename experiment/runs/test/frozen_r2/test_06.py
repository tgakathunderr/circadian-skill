import tally


def solve(schedule):
    return len({ev["day"] for ev in schedule.events(limit=schedule.size())})
