import tally
def solve(items, limit):
    I = tally.Inventory(items)
    out = {"src": [(i["sku"], i["qty"], i["price"]) for i in items], "skus": I.skus()}
    out["q"] = [I.quantity(s) for s in I.skus()]
    out["p"] = [I.price(s) for s in I.skus()]
    out["v"] = [I.value(s) for s in I.skus()]
    out["total"] = I.total()
    return str(out)
