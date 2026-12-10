import tally

def solve(schedule, d):
    evs = schedule.events(day=d, limit=schedule.size())
    evs = [e for e in evs if e["day"] == d]
    last = max(evs, key=lambda e: (e["start"], e["title"]))
    return last["title"]
