def solve(queue, newcomers):
    for name in newcomers:
        queue.push(name)
    return queue.peek()
