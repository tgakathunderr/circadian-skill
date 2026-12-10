import tally


def solve(queue):
    order = []
    while not queue.empty():
        order.append(queue.pop())
    return order
