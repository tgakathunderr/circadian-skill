import tally

ev = [{"title": "e%02d" % i, "day": 1 + i % 2, "start": i, "end": i + 5} for i in range(30)]
s = tally.Schedule(ev)
assert s.size() == 30
assert len(s.events()) == 8
assert len(s.events(day=1)) == 8
assert len(s.events(limit=s.size())) == 30
assert len(s.events(day=1, limit=s.size())) == 15
assert len(s.events(day=2, limit=3)) == 3
allv = s.events(limit=s.size())
assert allv == sorted(allv, key=lambda e: (e["day"], e["start"], e["title"]))
