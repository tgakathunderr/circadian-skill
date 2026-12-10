import tally

def solve(queue):
    drained = []
    while not queue.empty():
        drained.append(queue.pop())
    return drained[::-1]
