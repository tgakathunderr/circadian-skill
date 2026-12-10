import tally


def _arrival(queue):
    out = []
    while not queue.empty():
        out.append(queue.pop())
    out.reverse()
    return out


def solve(queue, name):
    order = _arrival(queue)
    return order.index(name) + 1 if name in order else 0
