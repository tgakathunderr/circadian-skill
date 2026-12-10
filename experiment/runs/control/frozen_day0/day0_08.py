import tally


def solve(queue, k):
    return [queue.pop() for _ in range(k)]
