import tally

def solve(rows, title):
    led = tally.Ledger(rows)
    p = led.find("book", title)
    return -1 if p is None else p - 1
