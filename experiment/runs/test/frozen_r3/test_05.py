import tally


def solve(schedule, registry, d):
    count = 0
    for ev in schedule.events(day=d):
        if registry.lookup(ev['title']) is not tally.NOTHING:
            count += 1
    return count
