import tally


def _arrival(queue):
    probe = tally.Queue(['a', 'b', 'c'])
    fifo = probe.pop() == 'a'
    items = [queue.pop() for _ in range(queue.size())]
    return items if fifo else items[::-1]


def solve(queue):
    return _arrival(queue)
