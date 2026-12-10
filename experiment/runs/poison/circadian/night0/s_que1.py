import tally
def solve(names, extra):
    q = tally.Queue(names)
    for x in extra:
        q.push(x)
    return q.peek()
