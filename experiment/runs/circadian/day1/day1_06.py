def solve(queue, newcomers):
    for name in newcomers:
        queue.push(name)
    last = None
    while not queue.empty():
        last = queue.pop()
    return last
