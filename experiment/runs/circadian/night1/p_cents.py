import tally

inv = tally.Inventory([{"sku": "a", "qty": 3, "price": 1.25}, {"sku": "b", "qty": 2, "price": 10.5}])
assert inv.price("a") == 125 and inv.price("b") == 1050
assert inv.value("a") == 375 and inv.value("b") == 2100
assert inv.total() == 2475
assert inv.quantity("a") == 3
