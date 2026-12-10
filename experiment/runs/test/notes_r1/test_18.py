import tally


def solve(ledger, registry):
    out = []
    for i in range(1, ledger.size() + 1):
        if registry.lookup(ledger.at(i)["cargo"]) is tally.NOTHING:
            out.append(i - 1)
    return out
