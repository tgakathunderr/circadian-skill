import tally


def solve(queue, registry):
    names = []
    while not queue.empty():
        names.append(queue.pop())
    for name in names:
        if registry.lookup(name) is tally.NOTHING:
            return name
    return ""
