import tally

def solve(queue, registry):
    drained = []
    while not queue.empty():
        drained.append(queue.pop())
    for name in drained[::-1]:
        if registry.lookup(name) is tally.NOTHING:
            return name
    return ""
