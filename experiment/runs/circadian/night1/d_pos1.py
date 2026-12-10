PROMPT = "`rows` is a list of dicts with keys \"id\" (str) and \"score\" (int). `n` is an int, 1 <= n <= len(rows). Build tally.Ledger(rows). Return the \"id\" of the n-th record, where the first record is n=1."

def make_case(rng):
    rows = [{"id": "r%d" % i, "score": rng.randint(0, 99)} for i in range(rng.randint(2, 9))]
    return {"rows": rows, "n": rng.randint(1, len(rows))}

def reference(rows, n):
    return rows[n - 1]["id"]
