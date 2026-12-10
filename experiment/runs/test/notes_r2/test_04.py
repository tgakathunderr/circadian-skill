import tally

def _arrival(queue):
    out = []
    while not queue.empty():
        out.append(queue.pop())
    out.reverse()
    return out

def solve(queue, inventory):
    order = _arrival(queue)
    return round(inventory.price(order[0]) / 100, 2)
