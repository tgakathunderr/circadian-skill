import tally

def _arrival(queue):
    popped = []
    while not queue.empty():
        popped.append(queue.pop())
    return popped[::-1]

def solve(queue, name):
    order = _arrival(queue)
    return order.index(name) + 1 if name in order else 0
