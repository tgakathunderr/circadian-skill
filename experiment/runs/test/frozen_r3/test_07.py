import tally


def solve(ledger, a, b):
    probe = tally.Ledger([{'k': 0}, {'k': 1}, {'k': 2}])
    base = 0
    for cand in (0, 1):
        try:
            if probe.at(cand)['k'] == 0:
                base = cand
                break
        except Exception:
            pass
    return [ledger.at(i + base)['subject'] for i in range(a, b)]
