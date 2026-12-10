PROMPT = "`items` is a list of strings in arrival order (first element arrived first); build tally.Queue(items). `ops` is a list of operations, each either [\"push\", name] (name arrives now) or [\"serve\"] (serve the one waiting longest, if any; do nothing if the queue is empty). Return the list of names served, in the order served."

def make_case(rng):
    items = ["a%d" % j for j in range(rng.randint(0, 5))]
    ops = []
    for j in range(rng.randint(1, 14)):
        ops.append(["push", "n%d" % j] if rng.random() < 0.5 else ["serve"])
    return {"items": items, "ops": ops}

def reference(items, ops):
    q = list(items)
    out = []
    for op in ops:
        if op[0] == "push":
            q.append(op[1])
        elif q:
            out.append(q.pop(0))
    return out
