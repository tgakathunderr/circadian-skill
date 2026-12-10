def solve(queue, newcomers):
    for name in newcomers:
        queue.push(name)
    # pop is LIFO, so the last item popped is the earliest arrival
    last = None
    while not queue.empty():
        last = queue.pop()
    return last
