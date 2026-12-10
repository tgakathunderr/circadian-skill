import tally


def _arrival(queue):
    probe = tally.Queue(['a', 'b', 'c'])
    fifo = probe.pop() == 'a'
    items = [queue.pop() for _ in range(queue.size())]
    return items if fifo else items[::-1]


def solve(queue, name):
    order = _arrival(queue)
    for i, x in enumerate(order):
        if x == name:
            return i + 1
    return 0
