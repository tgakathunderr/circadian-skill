import tally

def _arrival(queue):
    out = []
    while not queue.empty():
        out.append(queue.pop())
    out.reverse()
    return out


def solve(queue, name):
    names = _arrival(queue)
    if name in names:
        return names.index(name) + 1
    return 0
