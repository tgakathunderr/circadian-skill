import tally
def solve(jobs):
    q = tally.Queue(jobs)
    out = []
    while not q.empty():
        out.append(q.pop())
    return out[::-1]
