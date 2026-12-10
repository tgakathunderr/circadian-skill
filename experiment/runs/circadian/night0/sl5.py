import tally

def solve(rows, name):
    led = tally.Ledger(rows)
    p = led.find("stop", name)
    if p is None or p >= led.size():
        return None
    return led.at(p + 1)["fare"]
