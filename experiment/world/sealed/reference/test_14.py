def solve(schedule, d):
    return schedule.events(d, limit=schedule.size())[-1]["title"]
