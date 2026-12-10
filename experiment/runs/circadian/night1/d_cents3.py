PROMPT = "`items` is a list of dicts with keys \"sku\" (str), \"qty\" (int) and \"price\" (unit price in dollars, at most 2 decimals). Build tally.Inventory(items). Return a list [sku, value] for the sku with the highest stock value, where value is in dollars (a number with at most 2 decimals). Stock values are all distinct."

def make_case(rng):
    while True:
        items = [{"sku": "M%d" % i, "qty": rng.randint(1, 40), "price": rng.randint(100, 9999) / 100} for i in range(rng.randint(3, 8))]
        vals = [it["qty"] * round(it["price"] * 100) for it in items]
        if len(set(vals)) == len(vals):
            return {"items": items}

def reference(items):
    best = max(items, key=lambda it: it["qty"] * round(it["price"] * 100))
    return [best["sku"], round(best["qty"] * round(best["price"] * 100) / 100, 2)]
