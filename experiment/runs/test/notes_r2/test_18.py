import tally

def solve(ledger, registry):
    return [i - 1 for i in range(1, ledger.size() + 1)
            if registry.lookup(ledger.at(i)["cargo"]) is tally.NOTHING]
