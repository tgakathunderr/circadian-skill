PROMPT = "`rows` is a list of dicts with keys \"id\" (str) and \"score\" (int). `target` is an id string, which may or may not be present (ids are unique). Build tally.Ledger(rows). Return the ordinal number of the record with that id, counting the first record as 1, or None if there is no such record."

def make_case(rng):
    rows = [{"id": "q%d" % i, "score": rng.randint(0, 99)} for i in range(rng.randint(2, 9))]
    pool = [r["id"] for r in rows] + ["zz"]
    return {"rows": rows, "target": rng.choice(pool)}

def reference(rows, target):
    for i, r in enumerate(rows):
        if r["id"] == target:
            return i + 1
    return None
