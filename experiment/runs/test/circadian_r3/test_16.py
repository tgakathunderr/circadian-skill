import tally


def solve(queue, name):
    popped = []
    while not queue.empty():
        popped.append(queue.pop())
    order = list(reversed(popped))
    if name in order:
        return order.index(name) + 1
    return 0
