def solve(ledger, registry):
    out = []
    for i in range(ledger.size()):
        if not registry.lookup(ledger.at(i)['cargo']):
            out.append(i)
    return out
