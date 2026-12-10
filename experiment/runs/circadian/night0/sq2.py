import tally

def solve(items, more):
    q = tally.Queue(items)
    for m in more:
        q.push(m)
    latest = q.peek()
    drained = []
    while not q.empty():
        drained.append(q.pop())
    return [drained[-1], latest]
