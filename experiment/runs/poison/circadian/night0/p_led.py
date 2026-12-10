import tally
rows = [{"k": "a", "v": 1}, {"k": "b", "v": 2}, {"k": "c", "v": 3}, {"k": "b", "v": 4}]
L = tally.Ledger(rows)
assert L.size() == 4
assert L.at(1)["k"] == "a" and L.at(4)["v"] == 4
for bad in (0, 5):
    try:
        L.at(bad)
        raise SystemExit("expected IndexError")
    except IndexError:
        pass
assert L.find("k", "b") == 2 and L.find("k", "zzz") is None
assert [r["v"] for r in L.window(2, 3)] == [2, 3]
assert [r["v"] for r in L.window(1, 4)] == [1, 2, 3, 4]
