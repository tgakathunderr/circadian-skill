PROMPT = "`items` is a list of dicts with keys \"sku\" (str, unique), \"qty\" (int) and \"price\" (unit price in dollars, at most 2 decimals). Build tally.Inventory(items) and return the total stock value in dollars (sum of qty times price) rounded to 2 decimals."
def make_case(rng):
    items = [{"sku": "s%d" % j, "qty": rng.randint(1, 20), "price": rng.randint(50, 5000) / 100} for j in range(rng.randint(1, 8))]
    return {"items": items}
def reference(items):
    return round(sum(i["qty"] * i["price"] for i in items), 2)
