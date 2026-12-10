import tally
def solve(names, k):
    q = tally.Queue(names)
    out = []
    while not q.empty():
        out.append(q.pop())
    return out[::-1][:k]
