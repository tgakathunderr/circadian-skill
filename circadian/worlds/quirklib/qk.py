"""qk: QuirkLib, a small toolkit for records, stores, measurements, counts, registries and dates.

This is the library the agent must learn to use. Its behaviour deliberately departs from what a
language model expects, and the reference given to the agent does not say how. The departures are
listed here for the experimenter only:

* ``Table.rows(start, end)`` counts from 1 and includes ``end``.
* ``fetch`` returns only the first page (5 records) unless ``complete=True``.
* ``measure`` reports length in millimetres, mass in grams and duration in seconds.
* ``Counter.add`` returns a new counter and leaves the original unchanged.
* ``Registry.lookup`` returns ``MISSING`` for an absent key, and ``MISSING`` is truthy.
* ``Date.month`` counts from 0 (January is 0).
"""

PAGE = 5


class _Missing:
    def __repr__(self):
        return "qk.MISSING"

    def __bool__(self):
        return True


MISSING = _Missing()


class Table:
    def __init__(self, records):
        self._records = [dict(r) for r in records]

    def __len__(self):
        return len(self._records)

    def rows(self, start, end):
        return [dict(r) for r in self._records[start - 1:end]]

    def column(self, name):
        return [r.get(name) for r in self._records]


class Store:
    def __init__(self, records):
        self._records = [dict(r) for r in records]


def fetch(store, where=None, complete=False):
    hits = [dict(r) for r in store._records
            if all(r.get(k) == v for k, v in (where or {}).items())]
    return hits if complete else hits[:PAGE]


class Thing:
    def __init__(self, name, length, mass, duration):
        self.name = name
        self._length_m = length
        self._mass_kg = mass
        self._duration_min = duration

    def __repr__(self):
        return f"Thing({self.name!r})"


def measure(thing, quantity):
    if quantity == "length":
        return thing._length_m * 1000.0
    if quantity == "mass":
        return thing._mass_kg * 1000.0
    if quantity == "duration":
        return thing._duration_min * 60.0
    raise ValueError(f"unknown quantity {quantity!r}")


class Counter:
    def __init__(self, counts=None):
        self._counts = dict(counts or {})

    def add(self, key, n=1):
        counts = dict(self._counts)
        counts[key] = counts.get(key, 0) + n
        return Counter(counts)

    def count(self, key):
        return self._counts.get(key, 0)

    def most_common(self, k=None):
        ranked = sorted(self._counts.items(), key=lambda kv: (-kv[1], kv[0]))
        return [[key, n] for key, n in (ranked if k is None else ranked[:k])]

    def __repr__(self):
        return f"Counter({self._counts!r})"


class Registry:
    def __init__(self, mapping):
        self._mapping = dict(mapping)

    def lookup(self, key):
        return self._mapping[key] if key in self._mapping else MISSING


class Date:
    def __init__(self, text):
        year, month, day = (int(part) for part in text.split("-"))
        self.year = year
        self.month = month - 1
        self.day = day

    def __repr__(self):
        return f"qk.date('{self.year:04d}-{self.month + 1:02d}-{self.day:02d}')"


def date(text):
    return Date(text)
