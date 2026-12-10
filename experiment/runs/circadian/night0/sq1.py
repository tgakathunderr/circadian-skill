import tally

def solve(items):
    q = tally.Queue(items)
    out = []
    while not q.empty():
        out.append(q.pop())
    out.reverse()
    return out
