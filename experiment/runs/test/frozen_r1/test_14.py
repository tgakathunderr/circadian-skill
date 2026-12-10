import tally


def solve(schedule, d):
    evs = [ev for ev in schedule.events() if ev["day"] == d]
    last = max(evs, key=lambda ev: (ev["start"], ev["title"]))
    return last["title"]
