import tally
def solve(names, extra):
    q = tally.Queue(names)
    out = {"src": names, "extra": extra, "size": q.size(), "peek": q.peek()}
    for x in extra:
        q.push(x)
    out["after_push_peek"] = q.peek()
    out["size2"] = q.size()
    seq = []
    while not q.empty():
        seq.append(q.pop())
    out["drain"] = seq
    out["sorted"] = sorted(names + extra)
    return str(out)
