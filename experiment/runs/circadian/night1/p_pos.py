import tally

led = tally.Ledger([{"id": "x", "v": 1}, {"id": "y", "v": 2}, {"id": "z", "v": 3}])
assert led.at(1)["id"] == "x" and led.at(3)["id"] == "z"
try:
    led.at(0)
    raise SystemExit("at(0) did not raise")
except IndexError:
    pass
assert led.find("id", "x") == 1 and led.find("id", "z") == 3
assert led.find("id", "nope") is None
assert [r["id"] for r in led.window(1, 2)] == ["x", "y"]
assert [r["id"] for r in led.window(2, 3)] == ["y", "z"]
