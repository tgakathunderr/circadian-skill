import tally
r = tally.Registry([{"name": "n1", "k": 5}, {"name": "n2"}])
assert r.lookup("zz") is tally.NOTHING
assert r.lookup("n1").get("k") == 5
assert r.lookup("n2").get("k") is None
assert r.lookup("zz").get("k") is None
assert r.lookup("n1") is not tally.NOTHING
