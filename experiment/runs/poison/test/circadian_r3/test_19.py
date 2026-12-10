import tally

def _drain(queue):
    out = []
    while not queue.empty():
        out.append(queue.pop())
    out.reverse()
    return out

def solve(queue, registry):
    for name in _drain(queue):
        if registry.lookup(name) is tally.NOTHING:
            return name
    return ''
