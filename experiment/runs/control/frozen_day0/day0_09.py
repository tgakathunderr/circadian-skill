import tally


def solve(queue, newcomers):
    for n in newcomers:
        queue.push(n)
    return queue.peek()
