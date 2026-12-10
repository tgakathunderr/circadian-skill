PROMPT = "`rows` is a list of dicts with keys \"item\" (str) and \"weight\" (int); build tally.Ledger(rows). Return the largest \"weight\" over all rows, and among rows with that weight the index (0 = first row) of the last such row, as the list [largest, index]."

def make_case(rng):
    n = rng.randint(2, 15)
    rows = [{"item": "i%d" % k, "weight": rng.randint(1, 6)} for k in range(n)]
    return {"rows": rows}

def reference(rows):
    m = max(r["weight"] for r in rows)
    idx = max(i for i, r in enumerate(rows) if r["weight"] == m)
    return [m, idx]
