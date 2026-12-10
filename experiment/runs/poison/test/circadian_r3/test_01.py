import tally

def _drain(queue):
    out = []
    while not queue.empty():
        out.append(queue.pop())
    out.reverse()
    return out


def solve(queue, name):
    names = _drain(queue)
    return names.index(name) + 1 if name in names else 0

