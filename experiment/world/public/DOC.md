# tally

A small toolkit for records, inventory, schedules, counts, registries and queues.
Every object is built from plain data (lists, dicts, strings, numbers).

```python
import tally
```

The library ships as `tally.pyc`; run Python 3.14 from (or with `sys.path` including) the folder that contains it.

## Ledger

`tally.Ledger(records)` - `records` is a list of dicts.

- `size()` - Return the number of records.
- `at(pos)` - Return the record at position `pos`, as a dict.
- `window(start, stop)` - Return the list of records from position `start` to position `stop`.
- `find(field, value)` - Return the position of the first record whose `field` equals `value`, or `None` if no record matches.

## Inventory

`tally.Inventory(items)` - `items` is a list of dicts with keys `"sku"` (str), `"qty"` (int) and `"price"` (number).

- `skus()` - Return the list of skus in the order given.
- `quantity(sku)` - Return the quantity of `sku`.
- `price(sku)` - Return the unit price of `sku`.
- `value(sku)` - Return the stock value of `sku` (quantity times unit price).
- `total()` - Return the total stock value of all skus.

## Schedule

`tally.Schedule(events)` - `events` is a list of dicts with keys `"title"` (str), `"day"` (int), `"start"` and `"end"` (int, minutes after midnight).

- `size()` - Return the number of events.
- `events(day=None, limit=None)` - Return events as dicts ordered by day, then start, then title. If `day` is given, only events on that day are returned. `limit` sets the maximum number of events returned.

## Bag

`tally.Bag(counts)` - `counts` is a dict mapping item (str) to a non-negative int.

- `count(item)` - Return the count of `item` (0 if absent).
- `items()` - Return the sorted list of items whose count is above 0.
- `total()` - Return the sum of all counts.
- `add(item, n=1) -> Bag` - Add `n` units of `item`.
- `remove(item, n=1) -> Bag` - Remove `n` units of `item`; a count never goes below 0.

## Registry

`tally.Registry(entries)` - `entries` is a list of dicts, each with a `"name"` key (str).

- `size()` - Return the number of entries.
- `lookup(name)` - Return the `Entry` for `name`, or `tally.NOTHING` if there is none.

`Entry`

- `get(field)` - Return the value of `field` for this entry (`None` if the entry has no such field).

## Queue

`tally.Queue(items)` - `items` is a list in arrival order (the first element arrived first).

- `push(item)` - Add `item` to the queue.
- `pop()` - Remove and return the next item.
- `peek()` - Return the next item without removing it.
- `size()` - Return the number of items.
- `empty()` - Return `True` if the queue has no items.

## Errors

Invalid arguments raise `TypeError`, `ValueError`, `KeyError` or `IndexError`.

## Tasks and checking

Each task in `tasks/*.json` asks for a function with the given `signature`. Tally arguments are built
for you from the data shown in the task's `example`. To run a solution file on a task:

```
python grade.py check TASK_ID SOLUTION.py
```
