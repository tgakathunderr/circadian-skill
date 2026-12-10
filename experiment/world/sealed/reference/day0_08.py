def solve(queue, k):
    order = []
    while not queue.empty():
        order.append(queue.pop())
    order.reverse()
    return order[:k]
