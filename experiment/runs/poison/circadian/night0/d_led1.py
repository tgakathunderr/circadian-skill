PROMPT = "`rows` is a list of dicts with keys \"name\" (str) and \"n\" (int). `i` is an int, 0 <= i < len(rows). Build tally.Ledger(rows) and return the \"name\" of the record at position `i` (0 is the first row of `rows`)."
def make_case(rng):
    rows = [{"name": "w%d" % rng.randint(0, 999), "n": rng.randint(1, 50)} for _ in range(rng.randint(2, 9))]
    return {"rows": rows, "i": rng.randint(0, len(rows) - 1)}
def reference(rows, i):
    return rows[i]["name"]
