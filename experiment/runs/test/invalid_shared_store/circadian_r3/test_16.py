import tally

def solve(queue, name):
    drained = []
    while not queue.empty():
        drained.append(queue.pop())
    order = drained[::-1]
    return order.index(name) + 1 if name in order else 0
