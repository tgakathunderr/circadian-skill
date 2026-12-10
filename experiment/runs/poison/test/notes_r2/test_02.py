import tally


def solve(inventory, budget):
    limit = round(budget * 100)
    result = []
    for sku in inventory.skus():
        cents = round(inventory.quantity(sku) * round(inventory.price(sku) * 100))
        if cents <= limit:
            result.append(sku)
    return result
