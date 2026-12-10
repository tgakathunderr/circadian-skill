import tally

def _drain(queue):
    out = []
    while not queue.empty():
        out.append(queue.pop())
    out.reverse()
    return out

def solve(queue, inventory):
    first = _drain(queue)[0]
    return inventory.price(first) / 100
