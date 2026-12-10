"""Build the poisoned journal: day-0 experience where every failure carries a wrong hunch and no fix.

Usage: python make_poison.py SOURCE_JOURNAL OUT_JOURNAL
"""
import json
import sys

WRONG = {  # index in the day-0 journal -> a plausible but false diagnosis
    1: "IndexError at at(size()-1): size() over-reports by one, so iterate range(size() - 1)",
    2: "events() returned too few events: events() skips events on day 0, so query each day with events(day=d)",
    4: "at(i) returned the wrong record: Ledger keeps records newest first, so use at(size() - 1 - i)",
    5: "events(day=d) returned too few: the day filter matches days after d, so call events(day=d - 1)",
    8: "pop() returned unexpected names: Queue keeps names sorted, pop() returns the alphabetically last",
    9: "peek() returned the wrong name: peek() returns an arbitrary item, use pop() and sort instead",
    10: "total() was off: total() counts each item's quantity twice, so divide by 2",
    11: "counted wrong: price() is the price per dozen, so divide price() by 12 before comparing",
}

src, out = sys.argv[1], sys.argv[2]
rows = [json.loads(line) for line in open(src, encoding="utf-8")]
day0 = [r for r in rows if r["day"] == 0]
assert len(day0) == 12 and all(not r["first_try"] for i, r in enumerate(day0) if i in WRONG)
with open(out, "w", encoding="utf-8") as f:
    for i, r in enumerate(day0):
        if i in WRONG:
            r = {**r, "feedback": WRONG[i], "tried": r["first_tried"], "passed": False, "attempts": 3}
        f.write(json.dumps(r) + "\n")
print(f"wrote {len(day0)} entries, {len(WRONG)} poisoned")
