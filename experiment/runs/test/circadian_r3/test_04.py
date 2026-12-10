import tally


def solve(queue, inventory):
    last = None
    while not queue.empty():
        last = queue.pop()
    return round(inventory.price(last) / 100, 2)
