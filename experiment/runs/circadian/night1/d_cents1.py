PROMPT = "`items` is a list of dicts with keys \"sku\" (str), \"qty\" (int) and \"price\" (unit price in dollars, at most 2 decimals). `threshold` is an int. Build tally.Inventory(items). Return, in dollars rounded to 2 decimals, the combined stock value of the skus whose quantity is below `threshold`."

def make_case(rng):
    items = [{"sku": "S%d" % i, "qty": rng.randint(0, 30), "price": rng.randint(100, 9999) / 100} for i in range(rng.randint(3, 8))]
    return {"items": items, "threshold": rng.randint(5, 25)}

def reference(items, threshold):
    total_cents = sum(it["qty"] * round(it["price"] * 100) for it in items if it["qty"] < threshold)
    return round(total_cents / 100, 2)
