import tally

def solve(rows, i):
    led = tally.Ledger(rows)
    return led.at(i + 1)["uses"]
