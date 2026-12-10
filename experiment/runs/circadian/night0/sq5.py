import tally

def solve(items, name):
    q = tally.Queue(items)
    order = []
    while not q.empty():
        order.append(q.pop())
    order.reverse()
    return order.index(name) if name in order else -1
