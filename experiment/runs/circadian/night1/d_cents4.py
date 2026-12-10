PROMPT = "`items` is a list of dicts with keys \"sku\" (str), \"qty\" (int) and \"price\" (unit price in dollars, at most 2 decimals); at least one qty is positive. Build tally.Inventory(items). Return the average unit price in dollars, weighted by quantity (total stock value divided by total units), rounded to 2 decimals."

def make_case(rng):
    items = [{"sku": "W%d" % i, "qty": rng.randint(0, 25), "price": rng.randint(100, 5000) / 100} for i in range(rng.randint(3, 7))]
    items[0]["qty"] = rng.randint(1, 25)
    return {"items": items}

def reference(items):
    cents = sum(it["qty"] * round(it["price"] * 100) for it in items)
    units = sum(it["qty"] for it in items)
    return round(cents / units / 100, 2)
