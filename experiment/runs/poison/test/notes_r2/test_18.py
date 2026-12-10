import tally


def solve(ledger, registry):
    return [
        i
        for i in range(ledger.size())
        if registry.lookup(ledger.at(i)["cargo"]) is tally.NOTHING
    ]
