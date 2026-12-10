import tally


def solve(queue, inventory):
    out = []
    while not queue.empty():
        out.append(queue.pop())
    out.reverse()
    return round(inventory.price(out[0]) / 100, 2)
