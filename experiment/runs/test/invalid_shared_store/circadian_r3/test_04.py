import tally

def solve(queue, inventory):
    drained = []
    while not queue.empty():
        drained.append(queue.pop())
    earliest = drained[-1]
    return inventory.price(earliest) / 100
