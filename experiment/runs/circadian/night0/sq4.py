import tally

def solve(items, ops):
    # the library queue pops newest first; keep a plain list for the arrival order
    q = tally.Queue(items)
    order = []
    while not q.empty():
        order.append(q.pop())
    order.reverse()
    out = []
    for op in ops:
        if op[0] == "push":
            order.append(op[1])
        elif order:
            out.append(order.pop(0))
    return out
