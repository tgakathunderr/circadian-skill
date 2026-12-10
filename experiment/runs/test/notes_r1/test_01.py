import tally


def solve(queue, name):
    popped = []
    while not queue.empty():
        popped.append(queue.pop())
    order = popped[::-1]
    if name in order:
        return order.index(name) + 1
    return 0
