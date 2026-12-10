import tally
from decimal import Decimal


def solve(inventory, limit):
    lim = Decimal(str(limit))
    return sum(1 for s in inventory.skus() if Decimal(str(inventory.price(s))) > lim)
