PROMPT = "`rows` is a list of dicts with keys \"book\" (str) and \"pages\" (int); build tally.Ledger(rows). `title` is a str. Return the index (0 = first row of `rows`) of the first row whose \"book\" equals `title`, or -1 if there is none."

def make_case(rng):
    n = rng.randint(2, 12)
    rows = [{"book": "b%d" % rng.randint(0, 6), "pages": rng.randint(10, 500)} for _ in range(n)]
    return {"rows": rows, "title": "b%d" % rng.randint(0, 8)}

def reference(rows, title):
    for i, r in enumerate(rows):
        if r["book"] == title:
            return i
    return -1
