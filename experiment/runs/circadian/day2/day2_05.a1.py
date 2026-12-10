def solve(queue, k):
    drained = []
    while not queue.empty():
        drained.append(queue.pop())
    drained.reverse()
    return drained[:k]
