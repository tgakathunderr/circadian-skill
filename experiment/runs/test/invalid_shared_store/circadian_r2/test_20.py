import tally

def solve(schedule, d):
    evs = schedule.events(day=d, limit=schedule.size())
    return max(evs, key=lambda e: (e["start"], e["title"]))["title"]
