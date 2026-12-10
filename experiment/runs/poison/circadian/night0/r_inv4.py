import tally
def solve(items, sku):
    I = tally.Inventory(items)
    return [I.quantity(sku), I.price(sku) / 100, round(I.value(sku) / 100, 2)]
