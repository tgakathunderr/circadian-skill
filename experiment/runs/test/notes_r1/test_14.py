import tally


def solve(schedule, d):
    evs = schedule.events(day=d, limit=schedule.size())
    evs = sorted(evs, key=lambda e: (e["start"], e["title"]))
    return evs[-1]["title"]
