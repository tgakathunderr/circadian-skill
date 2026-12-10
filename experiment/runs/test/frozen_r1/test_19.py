import tally


def _arrival(queue):
    probe = tally.Queue(['a', 'b', 'c'])
    fifo = probe.pop() == 'a'
    items = [queue.pop() for _ in range(queue.size())]
    return items if fifo else items[::-1]


def solve(queue, registry):
    for name in _arrival(queue):
        if registry.lookup(name) is tally.NOTHING:
            return name
    return ""
