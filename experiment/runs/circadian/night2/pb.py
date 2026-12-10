import tally
b = tally.Bag({"a": 2})
c = b.add("a", 3)
assert isinstance(c, tally.Bag) and c.count("a") == 5
d = c.remove("a", 9)
assert d.count("a") == 0 and d.items() == [] and d.total() == 0
assert tally.Bag({"x": 1}).remove("zz", 2).total() == 1
# original unchanged?
assert b.count("a") == 2, "add mutated the original"
assert c.count("a") == 5, "remove mutated the original"
