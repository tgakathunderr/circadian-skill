import tally
I = tally.Inventory([{"sku": "a", "qty": 3, "price": 12.5}, {"sku": "b", "qty": 2, "price": 0.99}])
assert I.skus() == ["a", "b"]
assert I.quantity("a") == 3 and I.quantity("b") == 2
assert I.price("a") == 1250 and I.price("b") == 99
assert I.value("a") == 3750 and I.value("b") == 198
assert I.total() == 3948
assert round(I.total() / 100, 2) == 39.48
