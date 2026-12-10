def solve(schedule):
    return sum(e["end"] - e["start"] for e in schedule.events(limit=schedule.size()))
