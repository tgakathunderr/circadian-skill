import tally


def solve(schedule, registry, d):
    return sum(
        1
        for e in schedule.events(day=d)
        if registry.lookup(e["title"]) is not tally.NOTHING
    )
