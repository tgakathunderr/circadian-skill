import tally


def solve(queue):
    out = []
    while not queue.empty():
        out.append(queue.pop())
    out.reverse()
    return out
