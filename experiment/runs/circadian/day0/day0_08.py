def solve(queue, k):
    # pop returns the most recently arrived item (LIFO), so reverse the drained order
    drained = []
    while not queue.empty():
        drained.append(queue.pop())
    drained.reverse()
    return drained[:k]
