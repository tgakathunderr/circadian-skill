import tally


def solve(queue, name):
    out = []
    while not queue.empty():
        out.append(queue.pop())
    out.reverse()
    if name in out:
        return out.index(name) + 1
    return 0
