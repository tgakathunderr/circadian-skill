import tally


def solve(ledger, registry):
    out = []
    for pos in range(1, ledger.size() + 1):
        rec = ledger.at(pos)
        if registry.lookup(rec["cargo"]) is tally.NOTHING:
            out.append(pos - 1)
    return out
