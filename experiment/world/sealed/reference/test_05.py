import tally

def solve(schedule, registry, d):
    return sum(1 for e in schedule.events(d, limit=schedule.size())
               if registry.lookup(e["title"]) is not tally.NOTHING)
