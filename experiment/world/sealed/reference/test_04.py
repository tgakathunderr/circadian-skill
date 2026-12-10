def solve(queue, inventory):
    last = None
    while not queue.empty():
        last = queue.pop()
    return inventory.price(last) / 100
