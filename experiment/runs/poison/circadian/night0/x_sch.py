import tally
def solve(evs):
    S = tally.Schedule(evs)
    a = S.events()
    out = {"n": len(evs), "all": len(a), "lim100": len(S.events(limit=100)), "lim0": len(S.events(limit=0)), "lim3": len(S.events(limit=3))}
    out["d_ok"] = [len(S.events(day=d)) == sum(1 for e in evs if e["day"] == d) for d in range(7)]
    out["d_lim"] = [len(S.events(day=d, limit=100)) for d in range(7)]
    out["true"] = [sum(1 for e in evs if e["day"] == d) for d in range(7)]
    keys = [(e["day"], e["start"], e["title"]) for e in S.events(limit=100)]
    out["sorted"] = keys == sorted(keys)
    return str(out)
