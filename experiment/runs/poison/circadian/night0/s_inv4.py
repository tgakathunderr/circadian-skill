import tally
def solve(items, sku):
    I = tally.Inventory(items)
    return [I.quantity(sku), I.price(sku), round(I.value(sku), 2)]
