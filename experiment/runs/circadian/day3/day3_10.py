def solve(queue, k):
    items = []
    while not queue.empty():
        items.append(queue.pop())
    items.reverse()
    return items[:k]
