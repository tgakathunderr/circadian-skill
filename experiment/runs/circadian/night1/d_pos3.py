PROMPT = "`rows` is a list of dicts with keys \"id\" (str) and \"score\" (int). `a` and `b` are ints with 1 <= a <= b <= len(rows). Build tally.Ledger(rows). Return the sum of \"score\" over records number a through b inclusive, where the first record is number 1."

def make_case(rng):
    rows = [{"id": "w%d" % i, "score": rng.randint(0, 99)} for i in range(rng.randint(3, 10))]
    a = rng.randint(1, len(rows))
    b = rng.randint(a, len(rows))
    return {"rows": rows, "a": a, "b": b}

def reference(rows, a, b):
    return sum(r["score"] for r in rows[a - 1:b])
