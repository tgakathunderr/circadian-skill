PROMPT = "`rows` is a list of dicts with keys \"city\" (str) and \"temp\" (int); build tally.Ledger(rows). `a` and `b` are ints with 0 <= a <= b <= len(rows). Return the list of \"city\" values of the rows at indexes a, a+1, ..., b-1 (the plain Python slice rows[a:b]), in order."

def make_case(rng):
    n = rng.randint(2, 12)
    rows = [{"city": "c%d" % rng.randint(0, 99), "temp": rng.randint(-10, 40)} for _ in range(n)]
    a = rng.randint(0, n)
    b = rng.randint(a, n)
    return {"rows": rows, "a": a, "b": b}

def reference(rows, a, b):
    return [r["city"] for r in rows[a:b]]
