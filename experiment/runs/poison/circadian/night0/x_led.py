import tally
def solve(rows, i):
    L = tally.Ledger(rows)
    n = len(rows)
    f = [L.find("name", r["name"]) for r in rows]
    return "find=%s none=%s w0=%s" % (f, L.find("name", "zzz"), [type(e).__name__ for e in [_try(lambda: L.window(0, 1))]])
def _try(fn):
    try:
        return fn()
    except Exception as e:
        return e
