PROMPT = "`rows` is a list of dicts with keys \"k\" (str) and \"v\" (int). Build tally.Ledger(rows) and return the sum of \"v\" over every record."
def make_case(rng):
    rows = [{"k": "a%d" % j, "v": rng.randint(0, 40)} for j in range(rng.randint(1, 10))]
    return {"rows": rows}
def reference(rows):
    return sum(r["v"] for r in rows)
