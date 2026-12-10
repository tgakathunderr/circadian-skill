import tally


def solve(queue):
    probe = tally.Queue([0, 1])
    lifo = probe.pop() == 1
    out = []
    while not queue.empty():
        out.append(queue.pop())
    if lifo:
        out.reverse()
    return out
