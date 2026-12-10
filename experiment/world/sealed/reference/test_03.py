def solve(queue):
    order = []
    while not queue.empty():
        order.append(queue.pop())
    order.reverse()
    return order
