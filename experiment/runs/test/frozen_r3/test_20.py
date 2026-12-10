import tally


def solve(schedule, d):
    evs = sorted(schedule.events(day=d), key=lambda e: (e['start'], e['title']))
    return evs[-1]['title']
