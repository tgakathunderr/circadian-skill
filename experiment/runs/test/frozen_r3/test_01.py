import tally


def _arrival(queue):
    probe = tally.Queue([0, 1])
    lifo = probe.pop() == 1
    out = []
    while not queue.empty():
        out.append(queue.pop())
    if lifo:
        out.reverse()
    return out


def solve(queue, name):
    order = _arrival(queue)
    if name in order:
        return order.index(name) + 1
    return 0
