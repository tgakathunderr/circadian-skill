import tally


def _arrival(queue):
    out = []
    while not queue.empty():
        out.append(queue.pop())
    out.reverse()
    return out


def solve(queue, inventory):
    first = _arrival(queue)[0]
    return round(inventory.price(first) / 100, 2)
