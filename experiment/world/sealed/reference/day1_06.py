def solve(queue, newcomers):
    for x in newcomers:
        queue.push(x)
    last = None
    while not queue.empty():
        last = queue.pop()
    return last
