import tally


def solve(ledger, registry):
    out = []
    for i in range(ledger.size()):
        rec = ledger.at(i + 1)
        if registry.lookup(rec["cargo"]) is tally.NOTHING:
            out.append(i)
    return out
