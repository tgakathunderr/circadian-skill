import tally


def solve(queue):
    popped = []
    while not queue.empty():
        popped.append(queue.pop())
    popped.reverse()
    return popped
