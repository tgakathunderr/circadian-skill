import tally


def solve(bag, ledger, a, b):
    probe = tally.Ledger([{'k': 0}, {'k': 1}, {'k': 2}])
    base = 0
    for cand in (0, 1):
        try:
            if probe.at(cand)['k'] == 0:
                base = cand
                break
        except Exception:
            pass
    for i in range(a, b):
        rec = ledger.at(i + base)
        bag = bag.add(rec['exhibit'], rec['visitors'])
    return bag.count(ledger.at(a + base)['exhibit'])
