import tally


def solve(queue, registry):
    popped = []
    while not queue.empty():
        popped.append(queue.pop())
    for name in popped[::-1]:
        if registry.lookup(name) is tally.NOTHING:
            return name
    return ""
