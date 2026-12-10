import tally


def solve(queue, inventory):
    probe = tally.Queue([0, 1])
    lifo = probe.pop() == 1
    out = []
    while not queue.empty():
        out.append(queue.pop())
    if lifo:
        out.reverse()
    return inventory.price(out[0])
