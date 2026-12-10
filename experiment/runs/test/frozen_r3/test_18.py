import tally


def solve(ledger, registry):
    probe = tally.Ledger([{'k': 0}, {'k': 1}, {'k': 2}])
    base = 0
    for cand in (0, 1):
        try:
            if probe.at(cand)['k'] == 0:
                base = cand
                break
        except Exception:
            pass
    out = []
    for i in range(ledger.size()):
        rec = ledger.at(i + base)
        if registry.lookup(rec['cargo']) is tally.NOTHING:
            out.append(i)
    return out
