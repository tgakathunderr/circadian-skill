def solve(queue):
    out = []
    while not queue.empty():
        out.append(queue.pop())
    return out
