import tally


def _arrival(queue):
    out = []
    while not queue.empty():
        out.append(queue.pop())
    out.reverse()
    return out


def solve(queue):
    return _arrival(queue)
