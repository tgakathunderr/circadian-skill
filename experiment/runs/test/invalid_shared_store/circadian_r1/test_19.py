import tally


def _arrival(queue):
    out = []
    while not queue.empty():
        out.append(queue.pop())
    out.reverse()
    return out


def solve(queue, registry):
    for name in _arrival(queue):
        if registry.lookup(name) is tally.NOTHING:
            return name
    return ""
