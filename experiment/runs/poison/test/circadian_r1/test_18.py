import tally

def solve(ledger, registry):
    out = []
    for i in range(ledger.size()):
        r = ledger.at(i + 1)
        if registry.lookup(r["cargo"]) is tally.NOTHING:
            out.append(i)
    return out
