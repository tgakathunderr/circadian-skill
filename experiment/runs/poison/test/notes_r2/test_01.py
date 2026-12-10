import tally


def solve(queue, name):
    names = []
    while not queue.empty():
        names.append(queue.pop())
    return names.index(name) + 1 if name in names else 0
