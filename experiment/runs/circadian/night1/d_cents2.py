PROMPT = "`items` is a list of dicts with keys \"sku\" (str), \"qty\" (int) and \"price\" (unit price in dollars, at most 2 decimals). `budget` is a price in dollars. Build tally.Inventory(items). Return the sorted list of skus whose unit price is at most `budget`."

def make_case(rng):
    items = [{"sku": "K%d" % i, "qty": rng.randint(1, 20), "price": rng.randint(50, 3000) / 100} for i in range(rng.randint(4, 9))]
    budget = rng.choice(items)["price"] if rng.random() < 0.5 else rng.randint(1, 30) + rng.randint(0, 99) / 100
    return {"items": items, "budget": budget}

def reference(items, budget):
    b = round(budget * 100)
    return sorted(it["sku"] for it in items if round(it["price"] * 100) <= b)
