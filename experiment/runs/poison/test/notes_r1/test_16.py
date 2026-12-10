import tally


def solve(queue, name):
    order = []
    while not queue.empty():
        order.append(queue.pop())
    return order.index(name) + 1 if name in order else 0
