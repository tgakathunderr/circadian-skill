import tally


def _arrival(queue):
    popped = []
    while not queue.empty():
        popped.append(queue.pop())
    popped.reverse()
    return popped


def solve(queue, name):
    order = _arrival(queue)
    if name in order:
        return order.index(name) + 1
    return 0
