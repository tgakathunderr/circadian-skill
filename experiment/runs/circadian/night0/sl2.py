import tally

def solve(rows, a, b):
    if a >= b:
        return []
    led = tally.Ledger(rows)
    return [r["city"] for r in led.window(a + 1, b)]
