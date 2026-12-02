"""QuirkLib must be fair (a correct qk solution passes every task) and must bite (the solution a
language model would write from common sense fails)."""

import pytest

from circadian.worlds.quirklib import QuirkLib
from circadian.worlds.quirklib.tasks import DOMAINS, dom

WORLD = QuirkLib()

GOOD = {
    "rows0": "def solve(table, n):\n    return table.rows(1, n)\n",
    "rows1": "def solve(table, n):\n    return table.rows(len(table) - n + 1, len(table))\n",
    "rows2": "def solve(table, a, b):\n    return table.rows(a, b)\n",
    "rows3": "def solve(table, k):\n    return table.rows(k + 1, len(table))\n",
    "fetch0": "import qk\ndef solve(store, value):\n    return len(qk.fetch(store, {{'{kind}': value}}, complete=True))\n",
    "fetch1": "import qk\ndef solve(store, value):\n    return sum(r['{qty}'] for r in qk.fetch(store, {{'{kind}': value}}, complete=True))\n",
    "fetch2": "import qk\ndef solve(store, value):\n    return sorted(r['name'] for r in qk.fetch(store, {{'{kind}': value}}, complete=True))\n",
    "measure0": "import qk\ndef solve(things):\n    return sum(qk.measure(t, 'length') for t in things) / 1000\n",
    "measure1": "import qk\ndef solve(things, limit):\n    return sum(qk.measure(t, 'mass') / 1000 > limit for t in things)\n",
    "measure2": "import qk\ndef solve(things):\n    return sum(qk.measure(t, 'duration') for t in things) / 60 / len(things)\n",
    "counter0": "def solve(counter, events, k):\n    for e in events:\n        counter = counter.add(e)\n    return counter.most_common(k)\n",
    "counter1": "def solve(counter, events, key):\n    for e in events:\n        counter = counter.add(e)\n    return counter.count(key)\n",
    "counter2": "def solve(counter, events):\n    for e in events:\n        counter = counter.add(e)\n    return counter\n",
    "missing0": "import qk\ndef solve(registry, names):\n    return sum(0 if registry.lookup(n) is qk.MISSING else registry.lookup(n) for n in names)\n",
    "missing1": "import qk\ndef solve(registry, names):\n    return [n for n in names if registry.lookup(n) is qk.MISSING]\n",
    "missing2": "import qk\ndef solve(registry, names, default):\n    return {{n: (default if registry.lookup(n) is qk.MISSING else registry.lookup(n)) for n in names}}\n",
    "dates0": "def solve(dates, m):\n    return sum(d.month + 1 == m for d in dates)\n",
    "dates1": "import calendar\ndef solve(dates):\n    return [calendar.month_name[d.month + 1] for d in dates]\n",
    "dates2": "def solve(dates):\n    return sum(d.month <= 2 for d in dates)\n",
    "combo0": "import qk\ndef solve(store, value, a, b):\n    return qk.fetch(store, {{'{kind}': value}}, complete=True)[a - 1:b]\n",
    "combo1": "import qk\ndef solve(store, counter, value, k):\n    for r in qk.fetch(store, {{'{qty}': value}}, complete=True):\n        counter = counter.add(r['{kind}'])\n    return counter.most_common(k)\n",
    "combo2": "import qk\ndef solve(registry, names):\n    return sum(qk.measure(registry.lookup(n), 'mass') / 1000 for n in names if registry.lookup(n) is not qk.MISSING)\n",
    "combo3": "import qk\ndef solve(registry, names, m):\n    return sum(registry.lookup(n) is not qk.MISSING and registry.lookup(n).month + 1 == m for n in names)\n",
}

NAIVE = {
    "rows0": "def solve(table, n):\n    return table.rows(0, n)\n",
    "rows1": "def solve(table, n):\n    return table.rows(len(table) - n, len(table))\n",
    "rows2": "def solve(table, a, b):\n    return table.rows(a - 1, b)\n",
    "rows3": "def solve(table, k):\n    return table.rows(k, len(table))\n",
    "fetch0": "import qk\ndef solve(store, value):\n    return len(qk.fetch(store, {{'{kind}': value}}))\n",
    "measure0": "import qk\ndef solve(things):\n    return sum(qk.measure(t, 'length') for t in things)\n",
    "counter0": "def solve(counter, events, k):\n    for e in events:\n        counter.add(e)\n    return counter.most_common(k)\n",
    "missing0": "def solve(registry, names):\n    return sum(registry.lookup(n) or 0 for n in names)\n",
    "dates0": "def solve(dates, m):\n    return sum(d.month == m for d in dates)\n",
}


def _all_templates():
    for family, count in [("rows", 4), ("fetch", 3), ("measure", 3), ("counter", 3), ("missing", 3),
                          ("dates", 3), ("combo", 4)]:
        for i in range(count):
            yield family, i


@pytest.mark.parametrize("family,index", list(_all_templates()))
@pytest.mark.parametrize("domain", ["warehouse", "orchestra"])
def test_correct_solution_passes(family, index, domain):
    d = dom(domain)
    for seed in (1, 2):
        task = WORLD.make_task(family, index, domain, seed, "train")
        code = GOOD[task.meta["template"]].format(kind=d.kind, qty=d.qty)
        outcome = WORLD.check(task, code)
        assert outcome.passed, (task.prompt, outcome.feedback)


@pytest.mark.parametrize("template", sorted(NAIVE))
def test_common_sense_fails(template):
    family, index = template[:-1], int(template[-1])
    d = dom("library")
    failures = 0
    for seed in range(6):
        task = WORLD.make_task(family, index, "library", seed, "train")
        failures += not WORLD.check(task, NAIVE[template].format(kind=d.kind, qty=d.qty)).passed
    assert failures >= 5


def test_splits_use_separate_domains():
    train = WORLD.tasks("train", 30, seed=0)
    held = WORLD.tasks("heldout", 30, seed=0)
    combo = WORLD.tasks("combo", 8, seed=0)
    train_domains = {t.meta["domain"] for t in train}
    assert train_domains.isdisjoint({t.meta["domain"] for t in held + combo})
    assert {t.family for t in train} == {"rows", "fetch", "measure", "counter", "missing", "dates"}
    assert all(t.family == "combo" for t in combo)


def test_tasks_are_reproducible():
    assert [t.id for t in WORLD.tasks("train", 10, seed=3)] == [t.id for t in WORLD.tasks("train", 10, seed=3)]


def test_broken_code_is_reported_not_raised():
    task = WORLD.make_task("rows", 0, "farm", 1, "train")
    outcome = WORLD.check(task, "def solve(:\n")
    assert not outcome.passed and outcome.error
    outcome = WORLD.check(task, "def solve(table, n):\n    while True: pass\n")
    assert not outcome.passed


def test_every_domain_is_known():
    assert set(DOMAINS) >= {"warehouse", "observatory"}
