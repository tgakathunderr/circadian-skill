import tally
def solve(evs):
    S = tally.Schedule(evs)
    tot = {d: 0 for d in range(7)}
    for d in range(7):
        tot[d] = sum(e["end"] - e["start"] for e in S.events(day=d))
    return max(range(7), key=lambda d: (tot[d], -d))
