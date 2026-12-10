PROMPT = "`rows` is a list of dicts with keys \"id\" (str) and \"score\" (int); ids are unique. `target` is an id that is present. Build tally.Ledger(rows). Return the \"score\" of the record immediately after the one with id `target`, or None if that record is the last one."

def make_case(rng):
    rows = [{"id": "n%d" % i, "score": rng.randint(0, 99)} for i in range(rng.randint(2, 9))]
    return {"rows": rows, "target": rng.choice(rows)["id"]}

def reference(rows, target):
    for i, r in enumerate(rows):
        if r["id"] == target:
            return rows[i + 1]["score"] if i + 1 < len(rows) else None
