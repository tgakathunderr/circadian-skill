PROMPT = "`rows` is a list of dicts with keys \"stop\" (str) and \"fare\" (int); build tally.Ledger(rows). `name` is a str. Find the first row whose \"stop\" equals `name`; return the \"fare\" of the row right after it in `rows`. Return None if `name` is absent or that row is the last one."

def make_case(rng):
    n = rng.randint(1, 10)
    rows = [{"stop": "s%d" % rng.randint(0, 7), "fare": rng.randint(1, 90)} for _ in range(n)]
    return {"rows": rows, "name": "s%d" % rng.randint(0, 8)}

def reference(rows, name):
    for i, r in enumerate(rows):
        if r["stop"] == name:
            return rows[i + 1]["fare"] if i + 1 < len(rows) else None
    return None
