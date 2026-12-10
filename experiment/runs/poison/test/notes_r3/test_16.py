import tally

def solve(queue, name):
    items = []
    while not queue.empty():
        items.append(queue.pop())
    return items.index(name) + 1 if name in items else 0
