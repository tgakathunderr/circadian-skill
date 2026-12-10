def solve(queue, k):
    popped = []
    while not queue.empty():
        popped.append(queue.pop())
    arrival = popped[::-1]
    return arrival[:k]
