import tally

def solve(items, k):
    q = tally.Queue(items)
    drained = []
    while not q.empty():
        drained.append(q.pop())
    drained.reverse()          # earliest first
    return drained[k:]
