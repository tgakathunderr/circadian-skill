import tally


def _arrival_order(queue, extra):
    for x in extra:
        queue.push(x)
    sentinel = "\x00__sentinel__"
    queue.push(sentinel)
    out = []
    while not queue.empty():
        out.append(queue.pop())
    idx = out.index(sentinel)
    lifo = idx == 0 and len(out) > 1
    out.pop(idx)
    if lifo:
        out.reverse()
    return out


def solve(queue, newcomers):
    return _arrival_order(queue, newcomers)[0]
