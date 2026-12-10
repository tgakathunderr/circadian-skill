import tally

def _drain(queue):
    out = []
    while not queue.empty():
        out.append(queue.pop())
    out.reverse()
    return out

def solve(queue):
    return _drain(queue)
