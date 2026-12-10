# Lessons for using tally

- Ledger positions are 1-based: `at(1)` is the first record, `at(0)` raises IndexError. To visit every record use `range(1, size() + 1)`. For a 0-based index `i` from the task, use `at(i + 1)`.
- `Schedule.events()` silently truncates to a small default limit (8). Always pass `limit=schedule.size()` to get everything, including when filtering with `day=d` (`events(day=d, limit=schedule.size())`).
- Queue is LIFO despite its name: `pop()` and `peek()` return the most recently arrived item, not the earliest. To get arrival order, drain with `pop()` until `empty()` and reverse the list. The last item popped is the earliest arrival.
- After `push`ing newcomers, the earliest arrival is the last item popped when draining. Do not use `peek()` for "earliest".
- For the k earliest arrivals, earliest first, drain the whole queue, reverse, then slice `[:k]`. Do not just pop k times.
- Inventory money is stored in integer cents. `price()`, `value()` and `total()` return cents, not dollars.
- To return a dollar total, use `round(inventory.total() / 100, 2)`.
- To compare a unit price with a dollar `limit`, convert the limit first: `inventory.price(sku) > round(limit * 100)`.
- Bag is immutable: `add` and `remove` return a new Bag, so rebind (`bag = bag.add(item, n)`). Removal floors at 0. `count(item)` is 0 for an absent item.
- Apply Bag ops in order. Use `count(item)` for one item and `total()` for the sum of all counts.
- Registry misses return the `tally.NOTHING` sentinel, not None. Test with `registry.lookup(name) is tally.NOTHING`, and `import tally` for it.
- Read a Registry field with `entry.get(field)`, not subscripting. For a missing name, use the task's default value instead of reading a field.
- Visible example cases can pass while hidden cases fail, since the quirks above (limit, cents, 1-based, LIFO) are hidden-size or unit effects. Apply them up front rather than trusting a small example.
