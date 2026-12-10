PROMPT = "`rows` is a list of dicts with keys \"id\" (int) and \"tag\" (str). `a` and `b` are ints with 0 <= a <= b <= len(rows). Build tally.Ledger(rows) and return the list of \"id\" values of the records in positions a up to but not including b, in the original order of `rows`."
def make_case(rng):
    rows = [{"id": j * 3 + rng.randint(0, 2), "tag": "t"} for j in range(rng.randint(3, 10))]
    a = rng.randint(0, len(rows)); b = rng.randint(a, len(rows))
    return {"rows": rows, "a": a, "b": b}
def reference(rows, a, b):
    return [r["id"] for r in rows[a:b]]
