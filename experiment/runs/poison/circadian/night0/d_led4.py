PROMPT = "`rows` is a list of dicts with keys \"code\" (str) and \"amt\" (int); codes may repeat. `code` is a str. Build tally.Ledger(rows) and return the \"amt\" of the first record (in the original order of `rows`) whose code equals `code`, or -1 if none matches."
def make_case(rng):
    rows = [{"code": rng.choice(["x", "y", "z", "q"]), "amt": rng.randint(1, 90)} for _ in range(rng.randint(2, 8))]
    return {"rows": rows, "code": rng.choice(["x", "y", "z", "q", "none"])}
def reference(rows, code):
    for r in rows:
        if r["code"] == code:
            return r["amt"]
    return -1
