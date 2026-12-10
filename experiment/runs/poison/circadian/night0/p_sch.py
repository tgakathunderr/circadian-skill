import tally
evs = [{"title": "e%02d" % i, "day": i % 3, "start": i * 10, "end": i * 10 + 5} for i in range(12)]
S = tally.Schedule(evs)
assert S.size() == 12
assert len(S.events()) == 8
assert len(S.events(limit=S.size())) == 12
assert len(S.events(day=0)) == 4 and len(S.events(day=2)) == 4
assert [e["title"] for e in S.events(day=1, limit=2)] == ["e01", "e04"]
many = tally.Schedule([{"title": "t%d" % i, "day": 0, "start": i, "end": i + 1} for i in range(10)])
assert len(many.events(day=0)) == 8 and len(many.events(day=0, limit=10)) == 10
