import tally


def solve(queue, inventory):
    popped = []
    while not queue.empty():
        popped.append(queue.pop())
    earliest = popped[-1]
    return round(inventory.price(earliest) / 100, 2)
