import tally

def solve(schedule, d):
    evs = schedule.events(day=d, limit=schedule.size())
    evs = [e for e in evs if e["day"] == d]
    return max(evs, key=lambda e: (e["start"], e["title"]))["title"]
