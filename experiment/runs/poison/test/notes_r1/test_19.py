import tally


def solve(queue, registry):
    while not queue.empty():
        name = queue.pop()
        if registry.lookup(name) is tally.NOTHING:
            return name
    return ""
