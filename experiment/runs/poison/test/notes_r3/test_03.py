import tally

def solve(queue):
    items = []
    while not queue.empty():
        items.append(queue.pop())
    return items
