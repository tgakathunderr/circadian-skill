import tally
q = tally.Queue(["first", "second", "third"])
assert q.peek() == "third"
q.push("fourth")
assert q.peek() == "fourth" and q.size() == 4
drained = []
while not q.empty():
    drained.append(q.pop())
assert drained == ["fourth", "third", "second", "first"]
assert drained[::-1][0] == "first"
