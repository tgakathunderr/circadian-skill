PROMPT = "`rows` is a list of dicts with keys \"tool\" (str) and \"uses\" (int); build tally.Ledger(rows). `i` is an int, 0 <= i < len(rows). Return the \"uses\" of the record at index `i`, where index 0 is the first row of `rows`."

def make_case(rng):
    n = rng.randint(3, 12)
    rows = [{"tool": "t%d" % rng.randint(0, 99), "uses": rng.randint(0, 50)} for _ in range(n)]
    return {"rows": rows, "i": rng.randint(0, n - 1)}

def reference(rows, i):
    return rows[i]["uses"]
