import tally


def solve(ledger, registry):
    out = []
    for i in range(ledger.size()):
        if registry.lookup(ledger.at(i + 1)["cargo"]) is tally.NOTHING:
            out.append(i)
    return out
