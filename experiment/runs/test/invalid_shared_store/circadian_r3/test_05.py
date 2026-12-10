import tally

def solve(schedule, registry, d):
    evs = schedule.events(day=d, limit=schedule.size())
    return sum(1 for e in evs if e["day"] == d and registry.lookup(e["title"]) is not tally.NOTHING)
