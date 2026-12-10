import tally

q = tally.Queue(["first", "second", "third"])
assert q.size() == 3
assert q.peek() == "third"
assert q.pop() == "third"
q.push("fourth")
assert q.peek() == "fourth"
out = []
while not q.empty():
    out.append(q.pop())
assert out == ["fourth", "second", "first"]
