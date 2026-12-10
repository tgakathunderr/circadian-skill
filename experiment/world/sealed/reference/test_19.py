import tally

def solve(queue, registry):
    order = []
    while not queue.empty():
        order.append(queue.pop())
    order.reverse()
    for x in order:
        if registry.lookup(x) is tally.NOTHING:
            return x
    return ""
