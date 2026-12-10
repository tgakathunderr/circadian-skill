def solve(queue, registry):
    while not queue.empty():
        x = queue.pop()
        if not registry.lookup(x):
            return x
    return ""
