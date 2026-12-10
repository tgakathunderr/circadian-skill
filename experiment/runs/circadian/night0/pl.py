import tally

led = tally.Ledger([{"k": c} for c in "abcdefg"])
assert led.at(1)["k"] == "a"
assert led.at(led.size())["k"] == "g"
assert [r["k"] for r in led.window(4, 5)] == ["d", "e"]
assert [r["k"] for r in led.window(1, 3)] == ["a", "b", "c"]
assert led.find("k", "a") == 1
assert led.find("k", "e") == 5
assert led.find("k", "zzz") is None
