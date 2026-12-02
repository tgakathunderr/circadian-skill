"""Procedural task families for QuirkLib.

Every task states what is wanted in terms of the raw data, and its reference answer is computed
from the raw data in plain Python. The agent must reach the same answer through ``qk``, whose
behaviour it does not know in advance. Families are the ground-truth themes; the agent never sees them.

Train and held-out tasks use different domains (different nouns, fields and names), and the
held-out "combo" tasks join two families in ways the train stream never does.
"""

from __future__ import annotations

import calendar
import random
from dataclasses import dataclass

DOMAINS = {
    # train domains
    "warehouse": ("crate", "crates", "category", ["tools", "food", "paper", "glass"], "units"),
    "library": ("book", "books", "genre", ["poetry", "history", "science", "drama"], "copies"),
    "clinic": ("sample", "samples", "ward", ["north", "south", "east", "west"], "vials"),
    "farm": ("animal", "animals", "breed", ["angus", "merino", "jersey", "suffolk"], "feed"),
    "school": ("student", "students", "house", ["oak", "ash", "elm", "yew"], "credits"),
    "bakery": ("loaf", "loaves", "flavour", ["rye", "spelt", "malt", "seed"], "batches"),
    # held-out domains
    "observatory": ("observation", "observations", "instrument", ["radio", "optical", "infrared", "xray"], "frames"),
    "shipyard": ("hull part", "hull parts", "dock", ["alpha", "beta", "gamma", "delta"], "rivets"),
    "orchestra": ("score", "scores", "section", ["strings", "brass", "winds", "percussion"], "pages"),
}
TRAIN_DOMAINS = ["warehouse", "library", "clinic", "farm", "school", "bakery"]
HELDOUT_DOMAINS = ["observatory", "shipyard", "orchestra"]
FAMILIES = ["rows", "fetch", "measure", "counter", "missing", "dates"]

_SYL = ["ka", "lo", "mi", "ten", "ra", "vo", "su", "bel", "dor", "fin", "ga", "hu", "ny", "pe", "zor"]


@dataclass(frozen=True)
class Dom:
    thing: str
    things: str
    kind: str
    kinds: list
    qty: str


def dom(name: str) -> Dom:
    return Dom(*DOMAINS[name])


def _name(rng: random.Random) -> str:
    return "".join(rng.choice(_SYL) for _ in range(rng.randint(2, 3))).capitalize()


def _names(rng, n):
    out = []
    while len(out) < n:
        candidate = _name(rng)
        if candidate not in out:
            out.append(candidate)
    return out


def _records(rng, d: Dom, n, kinds=None):
    kinds = kinds or d.kinds
    return [{"name": nm, d.kind: rng.choice(kinds), d.qty: rng.randint(1, 4)} for nm in _names(rng, n)]


def _things(rng, n):
    return [{"name": nm, "length": round(rng.uniform(0.2, 9.0), 2), "mass": round(rng.uniform(0.5, 40.0), 2),
             "duration": round(rng.uniform(1.0, 90.0), 1)} for nm in _names(rng, n)]


def _dates(rng, n):
    return [f"{rng.randint(2019, 2027):04d}-{rng.randint(1, 12):02d}-{rng.randint(1, 28):02d}"
            for _ in range(n)]


# Each template returns (prompt, kinds, make_case, reference). make_case(rng) -> raw args.

def _rows_templates(d: Dom):
    def first(rng):
        rec = _records(rng, d, rng.randint(6, 11))
        return {"table": rec, "n": rng.randint(1, len(rec) - 1)}

    def last(rng):
        rec = _records(rng, d, rng.randint(6, 11))
        return {"table": rec, "n": rng.randint(1, len(rec) - 1)}

    def window(rng):
        rec = _records(rng, d, rng.randint(7, 11))
        a = rng.randint(2, len(rec) - 3)
        return {"table": rec, "a": a, "b": rng.randint(a + 1, len(rec) - 1)}

    def after(rng):
        rec = _records(rng, d, rng.randint(6, 11))
        return {"table": rec, "k": rng.randint(1, len(rec) - 2)}

    tk = {"table": "Table"}
    return [
        (f"`table` is a qk.Table of {d.things} in arrival order. Return the first `n` {d.things} as a list of records.",
         {**tk, "n": "raw"}, first, lambda table, n: table[:n]),
        (f"`table` is a qk.Table of {d.things} in arrival order. Return the last `n` {d.things} as a list of records.",
         {**tk, "n": "raw"}, last, lambda table, n: table[-n:]),
        (f"`table` is a qk.Table of {d.things} in arrival order. Return the {d.things} from the `a`-th to the `b`-th "
         f"(the first {d.thing} is the 1st), both included, as a list of records.",
         {**tk, "a": "raw", "b": "raw"}, window, lambda table, a, b: table[a - 1:b]),
        (f"`table` is a qk.Table of {d.things} in arrival order. Skip the first `k` {d.things} and return the "
         f"records of all the rest, in order.",
         {**tk, "k": "raw"}, after, lambda table, k: table[k:]),
    ]


def _fetch_templates(d: Dom):
    def case(rng):
        kinds = d.kinds[:2]
        rec = _records(rng, d, rng.randint(9, 16), kinds)
        return {"store": rec, "value": rng.choice(kinds)}

    sk = {"store": "Store", "value": "raw"}
    match = lambda store, value: [r for r in store if r[d.kind] == value]
    return [
        (f"`store` is a qk.Store of {d.things}. Return how many {d.things} have {d.kind} equal to `value`.",
         sk, case, lambda store, value: len(match(store, value))),
        (f"`store` is a qk.Store of {d.things}. Return the total {d.qty} of the {d.things} whose {d.kind} is `value`.",
         sk, case, lambda store, value: sum(r[d.qty] for r in match(store, value))),
        (f"`store` is a qk.Store of {d.things}. Return the names of the {d.things} whose {d.kind} is `value`, "
         f"sorted alphabetically.",
         sk, case, lambda store, value: sorted(r["name"] for r in match(store, value))),
    ]


def _measure_templates(d: Dom):
    def case(rng):
        return {"things": _things(rng, rng.randint(3, 7))}

    def limit_case(rng):
        return {"things": _things(rng, rng.randint(4, 8)), "limit": round(rng.uniform(8.0, 30.0), 1)}

    tk = {"things": "Things"}
    return [
        (f"`things` is a list of qk.Thing {d.things}. Return their total length in metres.",
         tk, case, lambda things: round(sum(t["length"] for t in things), 6)),
        (f"`things` is a list of qk.Thing {d.things}. Return how many weigh more than `limit` kilograms.",
         {**tk, "limit": "raw"}, limit_case, lambda things, limit: sum(t["mass"] > limit for t in things)),
        (f"`things` is a list of qk.Thing {d.things}. Return their average duration in minutes.",
         tk, case, lambda things: round(sum(t["duration"] for t in things) / len(things), 6)),
    ]


def _counter_templates(d: Dom):
    def case(rng):
        past = {k: rng.randint(0, 5) for k in d.kinds if rng.random() < 0.7}
        return {"counter": past, "events": [rng.choice(d.kinds) for _ in range(rng.randint(3, 9))],
                "k": rng.randint(1, 3)}

    def key_case(rng):
        raw = case(rng)
        raw.pop("k")
        raw["key"] = rng.choice(raw["events"])
        return raw

    def ranked(counts, k=None):
        items = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))
        return [[key, n] for key, n in (items if k is None else items[:k])]

    def tally(counter, events):
        counts = dict(counter)
        for e in events:
            counts[e] = counts.get(e, 0) + 1
        return counts

    ck = {"counter": "Counter", "events": "raw"}
    return [
        (f"`counter` is a qk.Counter of past {d.kind} counts and `events` a list of new {d.kind}s. Record every "
         f"event, then return the `k` most common as [key, count] pairs (largest first, ties by key).",
         {**ck, "k": "raw"}, case, lambda counter, events, k: ranked(tally(counter, events), k)),
        (f"`counter` is a qk.Counter of past {d.kind} counts and `events` a list of new {d.kind}s. Record every "
         f"event, then return the count for `key`.",
         {**ck, "key": "raw"}, key_case, lambda counter, events, key: tally(counter, events).get(key, 0)),
        (f"`counter` is a qk.Counter of past {d.kind} counts and `events` a list of new {d.kind}s. Record every "
         f"event and return the updated qk.Counter.",
         ck, lambda rng: {kk: v for kk, v in case(rng).items() if kk != "k"},
         lambda counter, events: ranked(tally(counter, events))),
    ]


def _missing_templates(d: Dom):
    def case(rng):
        names = _names(rng, rng.randint(5, 9))
        known = {n: rng.randint(1, 9) for n in names if rng.random() < 0.6}
        return {"registry": known, "names": names}

    def default_case(rng):
        raw = case(rng)
        raw["default"] = rng.randint(0, 3)
        return raw

    rk = {"registry": "Registry", "names": "raw"}
    return [
        (f"`registry` is a qk.Registry mapping {d.thing} names to their {d.qty}. Return the total {d.qty} of the "
         f"names in `names`, counting unknown names as 0.",
         rk, case, lambda registry, names: sum(registry.get(n, 0) for n in names)),
        (f"`registry` is a qk.Registry mapping {d.thing} names to their {d.qty}. Return, in order, the names in "
         f"`names` that are not in the registry.",
         rk, case, lambda registry, names: [n for n in names if n not in registry]),
        (f"`registry` is a qk.Registry mapping {d.thing} names to their {d.qty}. Return a dict from each name in "
         f"`names` to its {d.qty}, using `default` for unknown names.",
         {**rk, "default": "raw"}, default_case,
         lambda registry, names, default: {n: registry.get(n, default) for n in names}),
    ]


def _month(text):
    return int(text.split("-")[1])


def _dates_templates(d: Dom):
    def case(rng):
        return {"dates": _dates(rng, rng.randint(5, 10))}

    def month_case(rng):
        raw = case(rng)
        raw["m"] = _month(rng.choice(raw["dates"]))
        return raw

    dk = {"dates": "Dates"}
    return [
        (f"`dates` is a list of qk.Date {d.thing} dates. Return how many fall in month `m` (1 = January).",
         {**dk, "m": "raw"}, month_case, lambda dates, m: sum(_month(x) == m for x in dates)),
        (f"`dates` is a list of qk.Date {d.thing} dates. Return the English month name (e.g. 'March') of each, "
         f"in order.",
         dk, case, lambda dates: [calendar.month_name[_month(x)] for x in dates]),
        (f"`dates` is a list of qk.Date {d.thing} dates. Return how many fall in the first quarter "
         f"(January to March).",
         dk, case, lambda dates: sum(_month(x) <= 3 for x in dates)),
    ]


def _combo_templates(d: Dom):
    def fetch_window(rng):
        kinds = d.kinds[:2]
        rec = _records(rng, d, rng.randint(12, 16), kinds)
        value = rng.choice(kinds)
        n = sum(r[d.kind] == value for r in rec)
        while n < 7:
            rec.append({"name": _name(rng) + "x" + str(len(rec)), d.kind: value, d.qty: rng.randint(1, 4)})
            n += 1
        return {"store": rec, "value": value, "a": 2, "b": rng.randint(5, n)}

    def fetch_count(rng):
        rec = _records(rng, d, rng.randint(12, 18))
        return {"store": rec, "counter": {}, "value": rng.randint(1, 2), "k": 2}

    def mass_case(rng):
        things = _things(rng, rng.randint(4, 7))
        names = [t["name"] for t in things] + _names(rng, 2)
        rng.shuffle(names)
        return {"registry": {t["name"]: t for t in things if rng.random() < 0.8}, "names": names}

    def date_case(rng):
        names = _names(rng, rng.randint(6, 9))
        known = {n: _dates(rng, 1)[0] for n in names if rng.random() < 0.7}
        m = _month(rng.choice(list(known.values()))) if known else 1
        return {"registry": known, "names": names, "m": m}

    def ranked(counts, k):
        return [[key, n] for key, n in sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))[:k]]

    def fetch_count_ref(store, counter, value, k):
        counts = dict(counter)
        for r in store:
            if r[d.qty] == value:
                counts[r[d.kind]] = counts.get(r[d.kind], 0) + 1
        return ranked(counts, k)

    return [
        (f"`store` is a qk.Store of {d.things}. Take every {d.thing} whose {d.kind} is `value`, in store order, and "
         f"return the `a`-th to the `b`-th of them (the first is the 1st), both included, as records.",
         {"store": "Store", "value": "raw", "a": "raw", "b": "raw"}, fetch_window,
         lambda store, value, a, b: [r for r in store if r[d.kind] == value][a - 1:b]),
        (f"`store` is a qk.Store of {d.things} and `counter` a qk.Counter. For every {d.thing} in the store whose "
         f"{d.qty} equals `value`, record its {d.kind} in the counter; return the `k` most common [key, count] "
         f"pairs (largest first, ties by key).",
         {"store": "Store", "counter": "Counter", "value": "raw", "k": "raw"}, fetch_count, fetch_count_ref),
        (f"`registry` is a qk.Registry mapping {d.thing} names to qk.Thing objects. Return the total mass in "
         f"kilograms of the things named in `names`, skipping unknown names.",
         {"registry": "ThingRegistry", "names": "raw"}, mass_case,
         lambda registry, names: round(sum(registry[n]["mass"] for n in names if n in registry), 6)),
        (f"`registry` is a qk.Registry mapping {d.thing} names to qk.Date objects. Return how many names in "
         f"`names` are known and fall in month `m` (1 = January).",
         {"registry": "DateRegistry", "names": "raw", "m": "raw"}, date_case,
         lambda registry, names, m: sum(n in registry and _month(registry[n]) == m for n in names)),
    ]


TEMPLATES = {"rows": _rows_templates, "fetch": _fetch_templates, "measure": _measure_templates,
             "counter": _counter_templates, "missing": _missing_templates, "dates": _dates_templates}
