import tally
def solve(names, m):
    q = tally.Queue(names)
    for _ in range(m):
        q.pop()
    return [q.size(), None if q.empty() else q.peek()]
