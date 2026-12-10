import tally


def solve(schedule, d):
    evs = [ev for ev in schedule.events(day=d, limit=schedule.size()) if ev["day"] == d]
    evs.sort(key=lambda ev: (ev["start"], ev["title"]))
    return evs[-1]["title"]
