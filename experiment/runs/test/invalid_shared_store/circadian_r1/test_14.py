import tally


def solve(schedule, d):
    evs = schedule.events(day=d, limit=schedule.size())
    last = max(evs, key=lambda e: (e["start"], e["title"]))
    return last["title"]
