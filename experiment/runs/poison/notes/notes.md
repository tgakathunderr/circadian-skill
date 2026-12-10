# Lessons about tally

- Bag: `add` and `remove` return a Bag. Rebind the result (`bag = bag.add(x, n)`) and apply ops in order. `count(item)` and `total()` worked first try.
- Registry: `lookup(name)` returns `tally.NOTHING` when absent, so test with `is tally.NOTHING`. Read fields with `entry.get(field)`. Import `tally` in the solution. This worked first try.
- Ledger: `size()` was reported to over-report by one. Iterate `range(size() - 1)` when walking records with `at(i)`, or `at(size()-1)` raises IndexError.
- Ledger: records were reported to be stored newest first. For "index i from the first record", use `at(size() - 1 - i)`, not `at(i)`.
- Schedule: `events()` with no arguments was reported to skip day 0. To get all events, query each day with `events(day=d)` and combine the results.
- Schedule: the `day` filter was reported to match days after `d`. To get events on day d, call `events(day=d - 1)`.
- Queue: `pop()` was reported to return the alphabetically last name, not the earliest arrival. Do not use it to get arrival order.
- Queue: `peek()` was reported to return an arbitrary item. For the earliest arrival, use `pop()` and sort, or work from the original arrival-order list.
- Inventory: `total()` was reported to count each item's quantity twice, so divide it by 2. Round money to 2 decimals.
- Inventory: `price(sku)` was reported to be the price per dozen, so divide by 12 before comparing to a unit price.
- Pattern: on a first try the straightforward API call was often wrong for Ledger, Schedule, Queue and Inventory. Expect off-by-one, ordering, filter and unit quirks there, and apply the corrections above up front.
- Pattern: Bag and Registry behaved as documented, so the DOC can be trusted for them.
- Caveat: every task that hit these quirks still ended as not passed after 3 attempts. The corrections above come from error feedback and were not confirmed by a later passing run.
