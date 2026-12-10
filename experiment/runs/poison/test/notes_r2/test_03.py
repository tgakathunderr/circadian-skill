import tally


def solve(queue):
    names = []
    while not queue.empty():
        names.append(queue.pop())
    return names
