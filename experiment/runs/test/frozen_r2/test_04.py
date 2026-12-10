import tally


def solve(queue, inventory):
    popped = []
    while not queue.empty():
        popped.append(queue.pop())
    popped.reverse()
    return inventory.price(popped[0])
