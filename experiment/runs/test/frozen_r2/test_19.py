import tally


def solve(queue, registry):
    popped = []
    while not queue.empty():
        popped.append(queue.pop())
    popped.reverse()
    for name in popped:
        if registry.lookup(name) is tally.NOTHING:
            return name
    return ""
