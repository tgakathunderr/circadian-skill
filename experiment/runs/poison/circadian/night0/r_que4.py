import tally
def solve(names, m):
    # pop() takes the most recently arrived, so serve the earliest by draining and reversing
    q = tally.Queue(names)
    order = []
    while not q.empty():
        order.append(q.pop())
    order = order[::-1]
    rest = order[m:]
    return [len(rest), rest[0] if rest else None]
