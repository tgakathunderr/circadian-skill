def solve(queue, newcomers):
    for x in newcomers:
        queue.push(x)
    return queue.peek()
