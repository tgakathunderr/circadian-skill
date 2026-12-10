import tally

def solve(rows):
    led = tally.Ledger(rows)
    best, idx = None, None
    for p in range(1, led.size() + 1):
        w = led.at(p)["weight"]
        if best is None or w >= best:
            best, idx = w, p - 1
    return [best, idx]
