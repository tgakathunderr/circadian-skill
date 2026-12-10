def solve(schedule, d):
    return len(schedule.events(d, limit=schedule.size()))
