import tally
def solve(names, k):
    q = tally.Queue(names)
    return [q.pop() for _ in range(k)]
