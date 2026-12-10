import tally
def solve(names, extra):
    q = tally.Queue(names)
    for x in extra:
        q.push(x)
    out = None
    while not q.empty():
        out = q.pop()
    return out
