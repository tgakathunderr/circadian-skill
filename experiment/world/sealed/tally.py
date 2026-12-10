"""tally: small helpers for records, inventory, schedules, counts, registries and queues."""

from decimal import Decimal

__all__ = ["Ledger", "Inventory", "Schedule", "Bag", "Registry", "Entry", "Queue", "NOTHING"]

_PAGE = 8


def _need_int(value, what):
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"{what} must be an int")
    return value


def _need_list_of_dicts(data, what):
    if not isinstance(data, list):
        raise TypeError(f"{what} must be a list of dicts")
    for row in data:
        if not isinstance(row, dict):
            raise TypeError(f"{what} must be a list of dicts")
    return data


class Ledger:
    """An ordered collection of records (dicts)."""

    def __init__(self, records):
        _need_list_of_dicts(records, "records")
        self.__rows = tuple(dict(r) for r in records)

    def size(self):
        """Return the number of records."""
        return len(self.__rows)

    def __check(self, pos):
        _need_int(pos, "position")
        if pos < 1 or pos > len(self.__rows):
            raise IndexError("position out of range")

    def at(self, pos):
        """Return the record at position pos, as a dict."""
        self.__check(pos)
        return dict(self.__rows[pos - 1])

    def window(self, start, stop):
        """Return the list of records from position start to position stop."""
        self.__check(start)
        self.__check(stop)
        if stop < start:
            return []
        return [dict(r) for r in self.__rows[start - 1:stop]]

    def find(self, field, value):
        """Return the position of the first record whose field equals value, or None."""
        for pos, row in enumerate(self.__rows, 1):
            if field in row and row[field] == value:
                return pos
        return None

    def __repr__(self):
        return f"<tally.Ledger with {len(self.__rows)} records>"


class Inventory:
    """Stock of skus with quantities and unit prices."""

    def __init__(self, items):
        _need_list_of_dicts(items, "items")
        order, qty, cents = [], {}, {}
        for item in items:
            try:
                sku, q, p = item["sku"], item["qty"], item["price"]
            except KeyError as exc:
                raise ValueError(f"item is missing key {exc}") from None
            if not isinstance(sku, str):
                raise TypeError("sku must be a str")
            if sku in qty:
                raise ValueError(f"duplicate sku {sku!r}")
            _need_int(q, "qty")
            if isinstance(p, bool) or not isinstance(p, (int, float)):
                raise TypeError("price must be a number")
            order.append(sku)
            qty[sku] = q
            cents[sku] = int((Decimal(str(p)) * 100).to_integral_value())
        self.__order = tuple(order)
        self.__qty = qty
        self.__cents = cents

    def __get(self, table, sku):
        if sku not in table:
            raise KeyError(sku)
        return table[sku]

    def skus(self):
        """Return the list of skus in the order given."""
        return list(self.__order)

    def quantity(self, sku):
        """Return the quantity of sku."""
        return self.__get(self.__qty, sku)

    def price(self, sku):
        """Return the unit price of sku."""
        return self.__get(self.__cents, sku)

    def value(self, sku):
        """Return the stock value of sku (quantity times unit price)."""
        return self.__get(self.__qty, sku) * self.__get(self.__cents, sku)

    def total(self):
        """Return the total stock value of all skus."""
        return sum(self.__qty[s] * self.__cents[s] for s in self.__order)

    def __repr__(self):
        return f"<tally.Inventory with {len(self.__order)} skus>"


class Schedule:
    """A set of timed events."""

    def __init__(self, events):
        _need_list_of_dicts(events, "events")
        rows = []
        for ev in events:
            try:
                title, day, start, end = ev["title"], ev["day"], ev["start"], ev["end"]
            except KeyError as exc:
                raise ValueError(f"event is missing key {exc}") from None
            if not isinstance(title, str):
                raise TypeError("title must be a str")
            _need_int(day, "day")
            _need_int(start, "start")
            _need_int(end, "end")
            if end < start:
                raise ValueError("end must not be before start")
            rows.append({"title": title, "day": day, "start": start, "end": end})
        rows.sort(key=lambda r: (r["day"], r["start"], r["title"]))
        self.__rows = tuple(rows)

    def size(self):
        """Return the number of events."""
        return len(self.__rows)

    def events(self, day=None, limit=None):
        """Return events as dicts ordered by day, start, title; optionally one day only."""
        if day is not None:
            _need_int(day, "day")
        if limit is None:
            limit = _PAGE
        _need_int(limit, "limit")
        if limit < 0:
            raise ValueError("limit must not be negative")
        rows = [r for r in self.__rows if day is None or r["day"] == day]
        return [dict(r) for r in rows[:limit]]

    def __repr__(self):
        return f"<tally.Schedule with {len(self.__rows)} events>"


class Bag:
    """Counts of items."""

    def __init__(self, counts):
        if not isinstance(counts, dict):
            raise TypeError("counts must be a dict")
        clean = {}
        for item, n in counts.items():
            if not isinstance(item, str):
                raise TypeError("items must be str")
            _need_int(n, "count")
            if n < 0:
                raise ValueError("counts must not be negative")
            if n:
                clean[item] = n
        self.__counts = clean

    def count(self, item):
        """Return the count of item (0 if absent)."""
        return self.__counts.get(item, 0)

    def items(self):
        """Return the sorted list of items whose count is above 0."""
        return sorted(self.__counts)

    def total(self):
        """Return the sum of all counts."""
        return sum(self.__counts.values())

    def __changed(self, item, delta):
        counts = dict(self.__counts)
        counts[item] = max(0, counts.get(item, 0) + delta)
        return Bag(counts)

    def add(self, item, n=1):
        """Add n units of item."""
        if not isinstance(item, str):
            raise TypeError("item must be a str")
        _need_int(n, "n")
        if n < 0:
            raise ValueError("n must not be negative")
        return self.__changed(item, n)

    def remove(self, item, n=1):
        """Remove n units of item (a count never goes below 0)."""
        if not isinstance(item, str):
            raise TypeError("item must be a str")
        _need_int(n, "n")
        if n < 0:
            raise ValueError("n must not be negative")
        return self.__changed(item, -n)

    def __repr__(self):
        return f"<tally.Bag with {len(self.__counts)} items>"


class Entry:
    """One registry entry."""

    def __init__(self, data):
        if not isinstance(data, dict):
            raise TypeError("entry data must be a dict")
        self.__data = dict(data)

    def get(self, field):
        """Return the value of field for this entry (None if absent)."""
        return self.__data.get(field)

    def __repr__(self):
        return f"<tally.Entry {self.__data.get('name')!r}>"


class _Nothing:
    __slots__ = ()

    def get(self, field):
        return None

    def __repr__(self):
        return "tally.NOTHING"


NOTHING = _Nothing()


class Registry:
    """Entries looked up by name."""

    def __init__(self, entries):
        _need_list_of_dicts(entries, "entries")
        table = {}
        for e in entries:
            if "name" not in e or not isinstance(e["name"], str):
                raise ValueError("each entry needs a str 'name'")
            table[e["name"]] = Entry(e)
        self.__table = table

    def size(self):
        """Return the number of entries."""
        return len(self.__table)

    def lookup(self, name):
        """Return the Entry for name, or tally.NOTHING if there is none."""
        return self.__table.get(name, NOTHING)

    def __repr__(self):
        return f"<tally.Registry with {len(self.__table)} entries>"


class Queue:
    """Items waiting to be served."""

    def __init__(self, items):
        if not isinstance(items, list):
            raise TypeError("items must be a list")
        self.__items = list(items)

    def push(self, item):
        """Add item to the queue."""
        self.__items.append(item)

    def pop(self):
        """Remove and return the next item."""
        if not self.__items:
            raise IndexError("pop from an empty queue")
        return self.__items.pop()

    def peek(self):
        """Return the next item without removing it."""
        if not self.__items:
            raise IndexError("peek at an empty queue")
        return self.__items[-1]

    def size(self):
        """Return the number of items."""
        return len(self.__items)

    def empty(self):
        """Return True if the queue has no items."""
        return not self.__items

    def __repr__(self):
        return f"<tally.Queue with {len(self.__items)} items>"
