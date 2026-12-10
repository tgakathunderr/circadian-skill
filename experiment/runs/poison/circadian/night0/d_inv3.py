PROMPT = "`items` is a list of dicts with keys \"sku\" (str, unique), \"qty\" (int) and \"price\" (unit price in dollars, at most 2 decimals). Build tally.Inventory(items) and return the sku (str) with the highest stock value (qty times price); the case guarantees no tie."
def make_case(rng):
    n = rng.randint(2, 8)
    vals = rng.sample(range(100, 9000), n)
    items = [{"sku": "s%d" % j, "qty": 1 + (v % 7), "price": v / 100} for j, v in enumerate(vals)]
    # ensure distinct values
    while len({round(i["qty"] * i["price"], 4) for i in items}) < n:
        items[-1]["price"] += 0.01
    return {"items": items}
def reference(items):
    return max(items, key=lambda i: i["qty"] * i["price"])["sku"]
