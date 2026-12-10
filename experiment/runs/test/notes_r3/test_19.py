import tally


def solve(queue, registry):
    out = []
    while not queue.empty():
        out.append(queue.pop())
    out.reverse()
    for name in out:
        if registry.lookup(name) is tally.NOTHING:
            return name
    return ""
