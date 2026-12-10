import tally

def _arrival(queue):
    out = []
    while not queue.empty():
        out.append(queue.pop())
    out.reverse()
    return out

def solve(queue, name):
    names = _arrival(queue)
    return names.index(name) + 1 if name in names else 0
