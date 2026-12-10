import tally


def solve(queue, registry):
    probe = tally.Queue([0, 1])
    lifo = probe.pop() == 1
    order = []
    while not queue.empty():
        order.append(queue.pop())
    if lifo:
        order.reverse()
    for name in order:
        if registry.lookup(name) is tally.NOTHING:
            return name
    return ""
