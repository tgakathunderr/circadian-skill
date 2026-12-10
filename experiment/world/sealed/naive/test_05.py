def solve(schedule, registry, d):
    return sum(1 for e in schedule.events(d) if registry.lookup(e["title"]))
