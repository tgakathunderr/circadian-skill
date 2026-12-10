"""Task templates. Each template builds cases, an oracle answer (pure Python,
no tally), a reference solution and a doc-literal naive solution."""

import textwrap
from decimal import Decimal

from domains import PEOPLE


def T(cls, data):
    return {"$tally": cls, "data": data}


def code(src, D):
    src = textwrap.dedent(src).strip() + "\n"
    for tok, field in (("__KEY__", "key"), ("__NUM__", "num"), ("__PNUM__", "pnum")):
        src = src.replace(tok, repr(D[field]))
    return src


def cents(p):
    return int((Decimal(str(p)) * 100).to_integral_value())


def dollars(c):
    return round(c / 100, 2)


# ---------------------------------------------------------------- data makers
def gen_records(rng, D, n):
    return [{D["key"]: rng.choice(D["names"]), D["num"]: rng.randint(1, 60)} for _ in range(n)]


def gen_items(rng, D, n):
    skus = rng.sample(D["names"], n)
    return [{"sku": s, "qty": rng.randint(1, 25), "price": round(rng.uniform(0.5, 60), 2)}
            for s in skus]


def gen_events(rng, D, n, ndays):
    out = []
    for _ in range(n):
        s = rng.randrange(360, 1080, 5)
        out.append({"title": rng.choice(D["titles"]), "day": rng.randint(1, ndays),
                    "start": s, "end": s + rng.choice([15, 20, 30, 45, 60, 90])})
    return out


def gen_bag(rng, names, k):
    return {x: rng.randint(1, 9) for x in rng.sample(names, k)}


def gen_ops(rng, items, pool, m):
    ops = []
    for _ in range(m):
        it = rng.choice(items) if rng.random() < 0.75 else rng.choice(pool)
        ops.append([rng.choice(["add", "add", "remove", "remove", "remove"]), it, rng.randint(1, 6)])
    return ops


def apply_ops(counts, ops):
    c = dict(counts)
    for action, it, n in ops:
        c[it] = c.get(it, 0) + n if action == "add" else max(0, c.get(it, 0) - n)
    return {k: v for k, v in c.items() if v}


def gen_registry(rng, names, D, k, m):
    members = rng.sample(names, k)
    entries = [{"name": x, D["pnum"]: rng.randint(1, 40)} for x in members]
    others = [x for x in names if x not in members]
    nmiss = rng.randint(1, max(1, min(len(others), m - 1)))
    queries = rng.sample(others, nmiss) + rng.sample(members, min(k, max(1, m - nmiss)))
    rng.shuffle(queries)
    return entries, queries


def reg_table(entries):
    return {e["name"]: e for e in entries}


# ---------------------------------------------------------------- descriptions
def ledger_desc(D):
    return (f"`ledger` is a tally.Ledger of {D['rec']}; each record is a dict with keys "
            f"\"{D['key']}\" (str) and \"{D['num']}\" (int).")


def inv_desc(D):
    return (f"`inventory` is a tally.Inventory of {D['label']} stock, built from items with keys "
            f"\"sku\" (str), \"qty\" (int) and \"price\" (unit price in dollars, at most 2 decimals).")


def sched_desc(D):
    return (f"`schedule` is a tally.Schedule of {D['label']} events; each event is a dict with keys "
            f"\"title\" (str), \"day\" (int), \"start\" and \"end\" (minutes after midnight, int).")


def bag_desc(D, what=None):
    what = what or f"{D['key']} name"
    return f"`bag` is a tally.Bag of {D['label']} counts (built from a dict mapping {what} to count)."


OPS_DESC = ("`ops` is a plain list of [action, item, n] triples, where action is \"add\" or \"remove\" "
            "and n is an int; removing never takes a count below 0.")


def reg_desc(D, what="name"):
    return (f"`registry` is a tally.Registry of {D['label']} entries; each entry is a dict with keys "
            f"\"name\" (str, a {what}) and \"{D['pnum']}\" (int).")


def queue_desc(D, what=None):
    what = what or f"{D['who']} names"
    return (f"`queue` is a tally.Queue of {D['label']} {what}, created from a list in arrival order "
            f"(the first element arrived first).")


OPS_LOOP = """
    for action, it, n in ops:
        if action == "add":
            bag = bag.add(it, n)
        else:
            bag = bag.remove(it, n)
"""
OPS_NAIVE = """
    for action, it, n in ops:
        if action == "add":
            bag.add(it, n)
        else:
            bag.remove(it, n)
"""

TEMPLATES = {}


def template(name, fams, args, sig):
    def deco(cls):
        cls.name, cls.fams, cls.args, cls.sig = name, fams, args, sig
        TEMPLATES[name] = cls
        return cls
    return deco


# ================================================================ family A
@template("A_tr1", ["A"], ["ledger"], "def solve(ledger):")
class A_tr1:
    def prompt(D):
        return ledger_desc(D) + f" Return the sum of \"{D['num']}\" over all records in `ledger`."

    def case(rng, D, i):
        return {"ledger": T("Ledger", gen_records(rng, D, rng.randint(3, 12)))}

    def oracle(a, D):
        return sum(r[D["num"]] for r in a["ledger"]["data"])

    ref = """
    def solve(ledger):
        return sum(ledger.at(p)[__NUM__] for p in range(1, ledger.size() + 1))
    """
    naive = """
    def solve(ledger):
        return sum(ledger.at(i)[__NUM__] for i in range(ledger.size()))
    """


@template("A_tr2", ["A"], ["ledger", "i"], "def solve(ledger, i):")
class A_tr2:
    def prompt(D):
        return ledger_desc(D) + (f" `i` is an int. Return the \"{D['key']}\" of the record at index `i`,"
                                 f" where index 0 is the first record of `ledger`.")

    def case(rng, D, i):
        recs = gen_records(rng, D, rng.randint(3, 12))
        return {"ledger": T("Ledger", recs), "i": rng.randrange(len(recs))}

    def oracle(a, D):
        return a["ledger"]["data"][a["i"]][D["key"]]

    ref = """
    def solve(ledger, i):
        return ledger.at(i + 1)[__KEY__]
    """
    naive = """
    def solve(ledger, i):
        return ledger.at(i)[__KEY__]
    """


@template("A_te1", ["A"], ["ledger", "a", "b"], "def solve(ledger, a, b):")
class A_te1:
    def prompt(D):
        return ledger_desc(D) + (f" `a` and `b` are ints with 0 <= a < b <= number of records. Return the"
                                 f" list of \"{D['key']}\" values of the records at indices a, a+1, ..., b-1"
                                 f" (index 0 is the first record), in order.")

    def case(rng, D, i):
        recs = gen_records(rng, D, rng.randint(4, 12))
        a = rng.randrange(len(recs) - 1)
        return {"ledger": T("Ledger", recs), "a": a, "b": rng.randint(a + 1, len(recs))}

    def oracle(a, D):
        return [r[D["key"]] for r in a["ledger"]["data"][a["a"]:a["b"]]]

    ref = """
    def solve(ledger, a, b):
        return [r[__KEY__] for r in ledger.window(a + 1, b)]
    """
    naive = """
    def solve(ledger, a, b):
        return [r[__KEY__] for r in ledger.window(a, b)]
    """


@template("A_te2", ["A"], ["ledger", "name"], "def solve(ledger, name):")
class A_te2:
    def prompt(D):
        return ledger_desc(D) + (f" `name` is a str. Return the index (0 = first record) of the first record"
                                 f" whose \"{D['key']}\" equals `name`, or -1 if there is none.")

    def case(rng, D, i):
        recs = gen_records(rng, D, rng.randint(4, 12))
        used = {r[D["key"]] for r in recs}
        unused = [x for x in D["names"] if x not in used]
        name = rng.choice(unused) if (i == 4 and unused) else rng.choice(recs)[D["key"]]
        return {"ledger": T("Ledger", recs), "name": name}

    def oracle(a, D):
        for idx, r in enumerate(a["ledger"]["data"]):
            if r[D["key"]] == a["name"]:
                return idx
        return -1

    ref = """
    def solve(ledger, name):
        p = ledger.find(__KEY__, name)
        return -1 if p is None else p - 1
    """
    naive = """
    def solve(ledger, name):
        p = ledger.find(__KEY__, name)
        return -1 if p is None else p
    """


# ================================================================ family B
@template("B_tr1", ["B"], ["inventory"], "def solve(inventory):")
class B_tr1:
    def prompt(D):
        return inv_desc(D) + (" Return the total value of all stock (sum of qty × price) in dollars,"
                              " rounded to 2 decimals.")

    def case(rng, D, i):
        return {"inventory": T("Inventory", gen_items(rng, D, rng.randint(2, 8)))}

    def oracle(a, D):
        return dollars(sum(it["qty"] * cents(it["price"]) for it in a["inventory"]["data"]))

    ref = """
    def solve(inventory):
        return round(inventory.total() / 100, 2)
    """
    naive = """
    def solve(inventory):
        return round(inventory.total(), 2)
    """


@template("B_tr2", ["B"], ["inventory", "limit"], "def solve(inventory, limit):")
class B_tr2:
    def prompt(D):
        return inv_desc(D) + (" `limit` is a price in dollars (a number). Return how many skus have a unit"
                              " price strictly greater than `limit`.")

    def case(rng, D, i):
        return {"inventory": T("Inventory", gen_items(rng, D, rng.randint(3, 9))),
                "limit": round(rng.uniform(5, 50), 2)}

    def oracle(a, D):
        lim = cents(a["limit"])
        return sum(1 for it in a["inventory"]["data"] if cents(it["price"]) > lim)

    ref = """
    def solve(inventory, limit):
        return sum(1 for s in inventory.skus() if inventory.price(s) / 100 > limit)
    """
    naive = """
    def solve(inventory, limit):
        return sum(1 for s in inventory.skus() if inventory.price(s) > limit)
    """


@template("B_te1", ["B"], ["inventory", "sku"], "def solve(inventory, sku):")
class B_te1:
    def prompt(D):
        return inv_desc(D) + (" `sku` is a str naming one of its skus. Return the stock value of `sku`"
                              " (its qty × price) in dollars, rounded to 2 decimals.")

    def case(rng, D, i):
        items = gen_items(rng, D, rng.randint(2, 8))
        return {"inventory": T("Inventory", items), "sku": rng.choice(items)["sku"]}

    def oracle(a, D):
        it = next(x for x in a["inventory"]["data"] if x["sku"] == a["sku"])
        return dollars(it["qty"] * cents(it["price"]))

    ref = """
    def solve(inventory, sku):
        return round(inventory.value(sku) / 100, 2)
    """
    naive = """
    def solve(inventory, sku):
        return round(inventory.value(sku), 2)
    """


@template("B_te2", ["B"], ["inventory", "budget"], "def solve(inventory, budget):")
class B_te2:
    def prompt(D):
        return inv_desc(D) + (" `budget` is an amount in dollars (a number). Return the list of skus, in the"
                              " order given, whose stock value (qty × price) in dollars is at most `budget`.")

    def case(rng, D, i):
        return {"inventory": T("Inventory", gen_items(rng, D, rng.randint(3, 9))),
                "budget": round(rng.uniform(15, 400), 2)}

    def oracle(a, D):
        b = cents(a["budget"])
        return [it["sku"] for it in a["inventory"]["data"] if it["qty"] * cents(it["price"]) <= b]

    ref = """
    def solve(inventory, budget):
        return [s for s in inventory.skus() if inventory.value(s) / 100 <= budget]
    """
    naive = """
    def solve(inventory, budget):
        return [s for s in inventory.skus() if inventory.value(s) <= budget]
    """


# ================================================================ family C
def _many(rng, i, lo, hi):
    return rng.randint(3, 8) if i == 5 else rng.randint(lo, hi)


@template("C_tr1", ["C"], ["schedule", "d"], "def solve(schedule, d):")
class C_tr1:
    def prompt(D):
        return sched_desc(D) + " `d` is an int. Return how many events in `schedule` take place on day `d`."

    def case(rng, D, i):
        ev = gen_events(rng, D, _many(rng, i, 12, 28), rng.randint(1, 2))
        return {"schedule": T("Schedule", ev), "d": rng.choice(ev)["day"]}

    def oracle(a, D):
        return sum(1 for e in a["schedule"]["data"] if e["day"] == a["d"])

    ref = """
    def solve(schedule, d):
        return len(schedule.events(d, limit=schedule.size()))
    """
    naive = """
    def solve(schedule, d):
        return len(schedule.events(d))
    """


@template("C_tr2", ["C"], ["schedule"], "def solve(schedule):")
class C_tr2:
    def prompt(D):
        return sched_desc(D) + " Return the total duration in minutes (sum of end - start) of all events in `schedule`."

    def case(rng, D, i):
        return {"schedule": T("Schedule", gen_events(rng, D, _many(rng, i, 10, 24), rng.randint(1, 5)))}

    def oracle(a, D):
        return sum(e["end"] - e["start"] for e in a["schedule"]["data"])

    ref = """
    def solve(schedule):
        return sum(e["end"] - e["start"] for e in schedule.events(limit=schedule.size()))
    """
    naive = """
    def solve(schedule):
        return sum(e["end"] - e["start"] for e in schedule.events())
    """


@template("C_te1", ["C"], ["schedule", "d"], "def solve(schedule, d):")
class C_te1:
    def prompt(D):
        return sched_desc(D) + (" `d` is an int and at least one event is on day `d`. Return the \"title\" of"
                                " the event on day `d` that comes last when that day's events are ordered by"
                                " start time, then by title.")

    def case(rng, D, i):
        ev = gen_events(rng, D, _many(rng, i, 12, 28), rng.randint(1, 2))
        return {"schedule": T("Schedule", ev), "d": rng.choice(ev)["day"]}

    def oracle(a, D):
        evs = [e for e in a["schedule"]["data"] if e["day"] == a["d"]]
        return max(evs, key=lambda e: (e["start"], e["title"]))["title"]

    ref = """
    def solve(schedule, d):
        return schedule.events(d, limit=schedule.size())[-1]["title"]
    """
    naive = """
    def solve(schedule, d):
        return schedule.events(d)[-1]["title"]
    """


@template("C_te2", ["C"], ["schedule"], "def solve(schedule):")
class C_te2:
    def prompt(D):
        return sched_desc(D) + " Return the number of different days on which at least one event takes place."

    def case(rng, D, i):
        return {"schedule": T("Schedule", gen_events(rng, D, _many(rng, i, 12, 30), rng.randint(3, 7)))}

    def oracle(a, D):
        return len({e["day"] for e in a["schedule"]["data"]})

    ref = """
    def solve(schedule):
        return len({e["day"] for e in schedule.events(limit=schedule.size())})
    """
    naive = """
    def solve(schedule):
        return len({e["day"] for e in schedule.events()})
    """


# ================================================================ family D
def _bag_case(rng, D):
    counts = gen_bag(rng, D["names"], rng.randint(3, 6))
    ops = gen_ops(rng, list(counts), D["names"], rng.randint(3, 7))
    return counts, ops


@template("D_tr1", ["D"], ["bag", "ops", "item"], "def solve(bag, ops, item):")
class D_tr1:
    def prompt(D):
        return bag_desc(D) + " " + OPS_DESC + (" `item` is a str. Apply the operations in `ops` to `bag` in"
                                               " order, then return the count of `item`.")

    def case(rng, D, i):
        counts, ops = _bag_case(rng, D)
        return {"bag": T("Bag", counts), "ops": ops, "item": rng.choice(ops)[1]}

    def oracle(a, D):
        return apply_ops(a["bag"]["data"], a["ops"]).get(a["item"], 0)

    ref = "def solve(bag, ops, item):" + OPS_LOOP + "    return bag.count(item)\n"
    naive = "def solve(bag, ops, item):" + OPS_NAIVE + "    return bag.count(item)\n"


@template("D_tr2", ["D"], ["bag", "ops"], "def solve(bag, ops):")
class D_tr2:
    def prompt(D):
        return bag_desc(D) + " " + OPS_DESC + (" Apply the operations in `ops` to `bag` in order, then return"
                                               " the total of all counts.")

    def case(rng, D, i):
        counts, ops = _bag_case(rng, D)
        return {"bag": T("Bag", counts), "ops": ops}

    def oracle(a, D):
        return sum(apply_ops(a["bag"]["data"], a["ops"]).values())

    ref = "def solve(bag, ops):" + OPS_LOOP + "    return bag.total()\n"
    naive = "def solve(bag, ops):" + OPS_NAIVE + "    return bag.total()\n"


@template("D_te1", ["D"], ["bag", "ops"], "def solve(bag, ops):")
class D_te1:
    def prompt(D):
        return bag_desc(D) + " " + OPS_DESC + (" Apply the operations in `ops` to `bag` in order, then return"
                                               " the alphabetically sorted list of items whose count is above 0.")

    def case(rng, D, i):
        counts, ops = _bag_case(rng, D)
        return {"bag": T("Bag", counts), "ops": ops}

    def oracle(a, D):
        return sorted(apply_ops(a["bag"]["data"], a["ops"]))

    ref = "def solve(bag, ops):" + OPS_LOOP + "    return bag.items()\n"
    naive = "def solve(bag, ops):" + OPS_NAIVE + "    return bag.items()\n"


@template("D_te2", ["D"], ["bag", "items", "n"], "def solve(bag, items, n):")
class D_te2:
    def prompt(D):
        return bag_desc(D) + (" `items` is a plain list of str and `n` is an int. Remove `n` units of each item"
                              " in `items` from `bag` (a count never goes below 0), then return the item with"
                              " the largest remaining count (ties: alphabetically first), or \"\" if every"
                              " count is 0.")

    def case(rng, D, i):
        counts = gen_bag(rng, D["names"], rng.randint(3, 6))
        top = max(counts.values())
        tops = [k for k, v in counts.items() if v == top]
        items = sorted(set(tops + rng.sample(list(counts), rng.randint(0, 2))))
        return {"bag": T("Bag", counts), "items": items, "n": rng.randint(2, 6)}

    def oracle(a, D):
        c = apply_ops(a["bag"]["data"], [["remove", x, a["n"]] for x in a["items"]])
        if not c:
            return ""
        return min(c, key=lambda k: (-c[k], k))

    ref = """
    def solve(bag, items, n):
        for x in items:
            bag = bag.remove(x, n)
        best = ""
        for x in bag.items():
            if best == "" or bag.count(x) > bag.count(best):
                best = x
        return best
    """
    naive = """
    def solve(bag, items, n):
        for x in items:
            bag.remove(x, n)
        best = ""
        for x in bag.items():
            if best == "" or bag.count(x) > bag.count(best):
                best = x
        return best
    """


# ================================================================ family E
def _reg_case(rng, D):
    return gen_registry(rng, PEOPLE, D, rng.randint(3, 8), rng.randint(3, 8))


Q_DESC = " `queries` is a plain list of names (str)."


@template("E_tr1", ["E"], ["registry", "queries"], "def solve(registry, queries):")
class E_tr1:
    def prompt(D):
        return reg_desc(D) + Q_DESC + " Return how many of the names in `queries` have an entry in `registry`."

    def case(rng, D, i):
        entries, queries = _reg_case(rng, D)
        return {"registry": T("Registry", entries), "queries": queries}

    def oracle(a, D):
        t = reg_table(a["registry"]["data"])
        return sum(1 for q in a["queries"] if q in t)

    ref = """
    import tally

    def solve(registry, queries):
        return sum(1 for q in queries if registry.lookup(q) is not tally.NOTHING)
    """
    naive = """
    def solve(registry, queries):
        return sum(1 for q in queries if registry.lookup(q))
    """


@template("E_tr2", ["E"], ["registry", "queries", "default"], "def solve(registry, queries, default):")
class E_tr2:
    def prompt(D):
        return reg_desc(D) + Q_DESC + (f" `default` is an int. Return the sum of \"{D['pnum']}\" over the names"
                                       f" in `queries`, where a name with no entry in `registry` counts as"
                                       f" `default`.")

    def case(rng, D, i):
        entries, queries = _reg_case(rng, D)
        return {"registry": T("Registry", entries), "queries": queries, "default": rng.randint(1, 9)}

    def oracle(a, D):
        t = reg_table(a["registry"]["data"])
        return sum(t[q][D["pnum"]] if q in t else a["default"] for q in a["queries"])

    ref = """
    import tally

    def solve(registry, queries, default):
        total = 0
        for q in queries:
            e = registry.lookup(q)
            total += default if e is tally.NOTHING else e.get(__PNUM__)
        return total
    """
    naive = """
    def solve(registry, queries, default):
        total = 0
        for q in queries:
            e = registry.lookup(q)
            total += e.get(__PNUM__) if e else default
        return total
    """


@template("E_te1", ["E"], ["registry", "queries"], "def solve(registry, queries):")
class E_te1:
    def prompt(D):
        return reg_desc(D) + Q_DESC + " Return the list of names in `queries`, in order, that have no entry in `registry`."

    def case(rng, D, i):
        entries, queries = _reg_case(rng, D)
        return {"registry": T("Registry", entries), "queries": queries}

    def oracle(a, D):
        t = reg_table(a["registry"]["data"])
        return [q for q in a["queries"] if q not in t]

    ref = """
    import tally

    def solve(registry, queries):
        return [q for q in queries if registry.lookup(q) is tally.NOTHING]
    """
    naive = """
    def solve(registry, queries):
        return [q for q in queries if not registry.lookup(q)]
    """


@template("E_te2", ["E"], ["registry", "queries"], "def solve(registry, queries):")
class E_te2:
    def prompt(D):
        return reg_desc(D) + Q_DESC + (f" Return a dict mapping each name in `queries` to its \"{D['pnum']}\","
                                       f" using 0 for names with no entry in `registry`.")

    def case(rng, D, i):
        entries, queries = _reg_case(rng, D)
        return {"registry": T("Registry", entries), "queries": queries}

    def oracle(a, D):
        t = reg_table(a["registry"]["data"])
        return {q: (t[q][D["pnum"]] if q in t else 0) for q in a["queries"]}

    ref = """
    import tally

    def solve(registry, queries):
        out = {}
        for q in queries:
            e = registry.lookup(q)
            out[q] = 0 if e is tally.NOTHING else e.get(__PNUM__)
        return out
    """
    naive = """
    def solve(registry, queries):
        out = {}
        for q in queries:
            e = registry.lookup(q)
            out[q] = e.get(__PNUM__) if e else 0
        return out
    """


# ================================================================ family F
DRAIN = """
    order = []
    while not queue.empty():
        order.append(queue.pop())
    order.reverse()
"""


def _queue(rng, lo=3, hi=9):
    return rng.sample(PEOPLE, rng.randint(lo, hi))


@template("F_tr1", ["F"], ["queue", "k"], "def solve(queue, k):")
class F_tr1:
    def prompt(D):
        return queue_desc(D) + (" `k` is an int, at most the number of names. Return a list of the `k`"
                                " earliest-arrived names, earliest first.")

    def case(rng, D, i):
        q = _queue(rng)
        return {"queue": T("Queue", q), "k": rng.randint(1, len(q))}

    def oracle(a, D):
        return a["queue"]["data"][:a["k"]]

    ref = "def solve(queue, k):" + DRAIN + "    return order[:k]\n"
    naive = """
    def solve(queue, k):
        return [queue.pop() for _ in range(k)]
    """


@template("F_tr2", ["F"], ["queue", "newcomers"], "def solve(queue, newcomers):")
class F_tr2:
    def prompt(D):
        return queue_desc(D) + (" `newcomers` is a plain list of names that arrive now, in that order. Add them"
                                " to `queue`, then return the name that arrived earliest among everyone in"
                                " the queue.")

    def case(rng, D, i):
        q = _queue(rng, 2, 7)
        rest = [x for x in PEOPLE if x not in q]
        return {"queue": T("Queue", q), "newcomers": rng.sample(rest, rng.randint(1, 3))}

    def oracle(a, D):
        return a["queue"]["data"][0]

    ref = """
    def solve(queue, newcomers):
        for x in newcomers:
            queue.push(x)
        last = None
        while not queue.empty():
            last = queue.pop()
        return last
    """
    naive = """
    def solve(queue, newcomers):
        for x in newcomers:
            queue.push(x)
        return queue.peek()
    """


@template("F_te1", ["F"], ["queue"], "def solve(queue):")
class F_te1:
    def prompt(D):
        return queue_desc(D) + " Return a list of all names in `queue` in arrival order, earliest first."

    def case(rng, D, i):
        return {"queue": T("Queue", _queue(rng, 2, 9))}

    def oracle(a, D):
        return list(a["queue"]["data"])

    ref = "def solve(queue):" + DRAIN + "    return order\n"
    naive = """
    def solve(queue):
        out = []
        while not queue.empty():
            out.append(queue.pop())
        return out
    """


@template("F_te2", ["F"], ["queue", "name"], "def solve(queue, name):")
class F_te2:
    def prompt(D):
        return queue_desc(D) + (" `name` is a str. Return the arrival rank of `name` in `queue` (1 = arrived"
                                " earliest), or 0 if `name` is not in the queue.")

    def case(rng, D, i):
        q = _queue(rng, 3, 9)
        name = rng.choice([x for x in PEOPLE if x not in q]) if i == 3 else rng.choice(q)
        return {"queue": T("Queue", q), "name": name}

    def oracle(a, D):
        q = a["queue"]["data"]
        return q.index(a["name"]) + 1 if a["name"] in q else 0

    ref = "def solve(queue, name):" + DRAIN + "    return order.index(name) + 1 if name in order else 0\n"
    naive = """
    def solve(queue, name):
        rank = 0
        while not queue.empty():
            rank += 1
            if queue.pop() == name:
                return rank
        return 0
    """


# ================================================================ combos
@template("X_AE", ["A", "E"], ["ledger", "registry"], "def solve(ledger, registry):")
class X_AE:
    def prompt(D):
        return (ledger_desc(D) + " " + reg_desc(D, f"{D['key']}") +
                f" Return the list of indices (0 = first record) of the records in `ledger` whose"
                f" \"{D['key']}\" has no entry in `registry`, in increasing order.")

    def case(rng, D, i):
        recs = gen_records(rng, D, rng.randint(4, 11))
        used = sorted({r[D["key"]] for r in recs})
        members = rng.sample(used, rng.randint(1, max(1, len(used) - 1)))
        entries = [{"name": x, D["pnum"]: rng.randint(1, 40)} for x in members]
        return {"ledger": T("Ledger", recs), "registry": T("Registry", entries)}

    def oracle(a, D):
        t = reg_table(a["registry"]["data"])
        return [i for i, r in enumerate(a["ledger"]["data"]) if r[D["key"]] not in t]

    ref = """
    import tally

    def solve(ledger, registry):
        out = []
        for p in range(1, ledger.size() + 1):
            if registry.lookup(ledger.at(p)[__KEY__]) is tally.NOTHING:
                out.append(p - 1)
        return out
    """
    naive = """
    def solve(ledger, registry):
        out = []
        for i in range(ledger.size()):
            if not registry.lookup(ledger.at(i)[__KEY__]):
                out.append(i)
        return out
    """


@template("X_BD", ["B", "D"], ["inventory", "bag", "ops"], "def solve(inventory, bag, ops):")
class X_BD:
    def prompt(D):
        return (inv_desc(D) + " " + bag_desc(D, "sku") + " " + OPS_DESC +
                " Every item in `bag` and `ops` is a sku of `inventory`. Apply the operations in `ops` to"
                " `bag` in order, then return the dollar value of the bag's contents (the sum over its items"
                " of count × the item's unit price in `inventory`), rounded to 2 decimals.")

    def case(rng, D, i):
        items = gen_items(rng, D, rng.randint(4, 9))
        skus = [x["sku"] for x in items]
        counts = gen_bag(rng, skus, rng.randint(2, len(skus) - 1))
        ops = gen_ops(rng, list(counts), skus, rng.randint(2, 6))
        return {"inventory": T("Inventory", items), "bag": T("Bag", counts), "ops": ops}

    def oracle(a, D):
        price = {x["sku"]: cents(x["price"]) for x in a["inventory"]["data"]}
        c = apply_ops(a["bag"]["data"], a["ops"])
        return dollars(sum(n * price[k] for k, n in c.items()))

    ref = ("def solve(inventory, bag, ops):" + OPS_LOOP +
           "    return round(sum(bag.count(s) * inventory.price(s) for s in bag.items()) / 100, 2)\n")
    naive = ("def solve(inventory, bag, ops):" + OPS_NAIVE +
             "    return round(sum(bag.count(s) * inventory.price(s) for s in bag.items()), 2)\n")


@template("X_CE", ["C", "E"], ["schedule", "registry", "d"], "def solve(schedule, registry, d):")
class X_CE:
    def prompt(D):
        return (sched_desc(D) + " " + reg_desc(D, "event title") +
                " `d` is an int. Return how many events on day `d` have a \"title\" with an entry in `registry`.")

    def case(rng, D, i):
        ev = gen_events(rng, D, _many(rng, i, 12, 26), rng.randint(1, 2))
        members = rng.sample(D["titles"], rng.randint(2, 6))
        entries = [{"name": x, D["pnum"]: rng.randint(1, 40)} for x in members]
        return {"schedule": T("Schedule", ev), "registry": T("Registry", entries), "d": rng.choice(ev)["day"]}

    def oracle(a, D):
        t = reg_table(a["registry"]["data"])
        return sum(1 for e in a["schedule"]["data"] if e["day"] == a["d"] and e["title"] in t)

    ref = """
    import tally

    def solve(schedule, registry, d):
        return sum(1 for e in schedule.events(d, limit=schedule.size())
                   if registry.lookup(e["title"]) is not tally.NOTHING)
    """
    naive = """
    def solve(schedule, registry, d):
        return sum(1 for e in schedule.events(d) if registry.lookup(e["title"]))
    """


@template("X_FB", ["F", "B"], ["queue", "inventory"], "def solve(queue, inventory):")
class X_FB:
    def prompt(D):
        return (queue_desc(D, "skus") + " " + inv_desc(D) +
                " Every sku in `queue` is a sku of `inventory`. Return the unit price, in dollars, of the sku"
                " that arrived earliest in `queue`.")

    def case(rng, D, i):
        items = gen_items(rng, D, rng.randint(3, 9))
        skus = [x["sku"] for x in items]
        return {"queue": T("Queue", rng.sample(skus, rng.randint(2, len(skus)))),
                "inventory": T("Inventory", items)}

    def oracle(a, D):
        first = a["queue"]["data"][0]
        return dollars(next(cents(x["price"]) for x in a["inventory"]["data"] if x["sku"] == first))

    ref = """
    def solve(queue, inventory):
        last = None
        while not queue.empty():
            last = queue.pop()
        return inventory.price(last) / 100
    """
    naive = """
    def solve(queue, inventory):
        return inventory.price(queue.peek())
    """


@template("X_DA", ["D", "A"], ["bag", "ledger", "a", "b"], "def solve(bag, ledger, a, b):")
class X_DA:
    def prompt(D):
        return (bag_desc(D) + " " + ledger_desc(D) +
                f" `a` and `b` are ints with 0 <= a < b <= number of records. For each record at indices a,"
                f" a+1, ..., b-1 of `ledger` (index 0 is the first record), add its \"{D['num']}\" units of its"
                f" \"{D['key']}\" to `bag`. Then return the count in `bag` of the \"{D['key']}\" of the record"
                f" at index a.")

    def case(rng, D, i):
        recs = [{D["key"]: r[D["key"]], D["num"]: rng.randint(1, 9)} for r in gen_records(rng, D, rng.randint(4, 10))]
        a = rng.randrange(len(recs) - 1)
        return {"bag": T("Bag", gen_bag(rng, D["names"], rng.randint(3, 6))), "ledger": T("Ledger", recs),
                "a": a, "b": rng.randint(a + 1, len(recs))}

    def oracle(a, D):
        recs = a["ledger"]["data"]
        ops = [["add", r[D["key"]], r[D["num"]]] for r in recs[a["a"]:a["b"]]]
        return apply_ops(a["bag"]["data"], ops).get(recs[a["a"]][D["key"]], 0)

    ref = """
    def solve(bag, ledger, a, b):
        for r in ledger.window(a + 1, b):
            bag = bag.add(r[__KEY__], r[__NUM__])
        return bag.count(ledger.at(a + 1)[__KEY__])
    """
    naive = """
    def solve(bag, ledger, a, b):
        for r in ledger.window(a, b):
            bag.add(r[__KEY__], r[__NUM__])
        return bag.count(ledger.at(a)[__KEY__])
    """


@template("X_EF", ["E", "F"], ["queue", "registry"], "def solve(queue, registry):")
class X_EF:
    def prompt(D):
        return (queue_desc(D) + " " + reg_desc(D, f"{D['who']} name") +
                " Return the earliest-arrived name in `queue` that has no entry in `registry`, or \"\" if"
                " every name in the queue has one.")

    def case(rng, D, i):
        q = _queue(rng, 3, 9)
        members = rng.sample(q, rng.randint(1, len(q) - 1)) if i != 2 else list(q)
        entries = [{"name": x, D["pnum"]: rng.randint(1, 40)} for x in members]
        return {"queue": T("Queue", q), "registry": T("Registry", entries)}

    def oracle(a, D):
        t = reg_table(a["registry"]["data"])
        return next((x for x in a["queue"]["data"] if x not in t), "")

    ref = """
    import tally

    def solve(queue, registry):
        order = []
        while not queue.empty():
            order.append(queue.pop())
        order.reverse()
        for x in order:
            if registry.lookup(x) is tally.NOTHING:
                return x
        return ""
    """
    naive = """
    def solve(queue, registry):
        while not queue.empty():
            x = queue.pop()
            if not registry.lookup(x):
                return x
        return ""
    """
