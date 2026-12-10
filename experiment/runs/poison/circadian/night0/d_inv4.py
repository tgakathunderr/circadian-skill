PROMPT = "`items` is a list of dicts with keys \"sku\" (str, unique), \"qty\" (int) and \"price\" (unit price in dollars, at most 2 decimals). `sku` is one of the skus. Build tally.Inventory(items) and return [quantity, unit price in dollars, stock value in dollars rounded to 2 decimals] for `sku`."
def make_case(rng):
    items = [{"sku": "s%d" % j, "qty": rng.randint(1, 20), "price": rng.randint(50, 5000) / 100} for j in range(rng.randint(2, 6))]
    return {"items": items, "sku": rng.choice(items)["sku"]}
def reference(items, sku):
    i = [x for x in items if x["sku"] == sku][0]
    return [i["qty"], i["price"], round(i["qty"] * i["price"], 2)]
