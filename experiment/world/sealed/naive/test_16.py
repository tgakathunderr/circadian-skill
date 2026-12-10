def solve(queue, name):
    rank = 0
    while not queue.empty():
        rank += 1
        if queue.pop() == name:
            return rank
    return 0
