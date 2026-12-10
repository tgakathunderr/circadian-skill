import tally

def solve(rows, target):
    led = tally.Ledger(rows)
    p = led.find("id", target)
    if p is None or p + 1 > led.size():
        return None
    return led.at(p + 1)["score"]
