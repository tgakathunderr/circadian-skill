import tally

def solve(ledger, registry):
    out = []
    for p in range(1, ledger.size() + 1):
        if registry.lookup(ledger.at(p)['cargo']) is tally.NOTHING:
            out.append(p - 1)
    return out
