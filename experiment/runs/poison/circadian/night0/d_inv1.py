PROMPT = "`items` is a list of dicts with keys \"sku\" (str, unique), \"qty\" (int) and \"price\" (unit price in dollars, at most 2 decimals). `limit` is a number of dollars. Build tally.Inventory(items) and return how many skus have unit price strictly greater than `limit`."
def make_case(rng):
    items = [{"sku": "s%d" % j, "qty": rng.randint(1, 20), "price": rng.randint(50, 5000) / 100} for j in range(rng.randint(2, 8))]
    return {"items": items, "limit": rng.choice([5, 10.5, 20, 35.25])}
def reference(items, limit):
    return sum(1 for i in items if i["price"] > limit)
