import tally


def solve(queue, name):
    probe = tally.Queue([0, 1])
    lifo = probe.pop() == 1
    order = []
    while not queue.empty():
        order.append(queue.pop())
    if lifo:
        order.reverse()
    if name in order:
        return order.index(name) + 1
    return 0
