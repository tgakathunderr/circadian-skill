def solve(queue, name):
    order = []
    while not queue.empty():
        order.append(queue.pop())
    order.reverse()
    return order.index(name) + 1 if name in order else 0
