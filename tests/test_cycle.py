"""The whole cycle with a scripted model: a day of failures, a night of dreaming, a better next day.

The scripted model writes naive ``rows`` code unless its prompt carries the lesson a night must
produce, so improvement can only come through the capability store.
"""

import itertools
import re
import tempfile
from pathlib import Path

import numpy as np

from circadian.features import featurize
from circadian.journal import Attempt, Experience
from circadian.lifecycle import Life
from circadian.llm import Scripted
from circadian.sleep.night import SleepConfig
from circadian.store import CapabilityStore, Card, Critic
from circadian.wake import salience
from circadian.wake.agent import AgentConfig
from circadian.worlds.quirklib import QuirkLib

LESSON = "qk.Table.rows(start, end) counts from 1 and includes end, so the first n records are rows(1, n)."

DREAM = '''```python
PROMPT = "`table` is a qk.Table of {plural}. Return the {which} `n` {plural} as a list of records."
KINDS = {{"table": "Table", "n": "raw"}}
def make_case(rng):
    recs = [{{"tag": "t%d" % i, "{field}": rng.randint(1, 9)}} for i in range(rng.randint(6, 10))]
    return {{"table": recs, "n": rng.randint(1, 5)}}
def reference(table, n):
    return {slice}
```'''

_counter = itertools.count()


def solution(prompt: str, knows: bool) -> str:
    task = prompt.rsplit("Task:", 1)[-1]
    first = "first `n`" in task
    last = "last `n`" in task
    window = "`a`-th" in task
    if "skills.first_records" in prompt and first:
        return "```python\nimport skills\ndef solve(table, n):\n    return skills.first_records(table, n)\n```"
    off = 0 if knows else -1
    if first:
        body = f"def solve(table, n):\n    return table.rows({1 + off}, n)\n"
    elif last:
        body = f"def solve(table, n):\n    return table.rows(len(table) - n + {1 + off}, len(table))\n"
    elif window:
        body = f"def solve(table, a, b):\n    return table.rows(a + {off}, b)\n"
    else:
        body = f"def solve(table, k):\n    return table.rows(k + {1 + off}, len(table))\n"
    return f"```python\n{body}```"


def brain(prompt: str, system) -> str:
    if "You are dreaming" in prompt:
        i = next(_counter)
        a = DREAM.format(plural=f"kites{i}", which="first", field=f"wind{i}", slice="table[:n]")
        b = DREAM.format(plural=f"lamps{i}", which="last", field=f"watt{i}", slice="table[-n:]")
        return a + "\n" + b
    if "name the general skill" in prompt:
        return "Selecting records by position with qk.Table.rows."
    if "Write one or two short lessons" in prompt:
        return LESSON
    if "Write one reusable helper" in prompt:
        return ('```python\nimport qk\ndef first_records(table, n):\n'
                '    """The first n records of a qk.Table."""\n    return table.rows(1, n)\n```')
    # It fixes its code once it sees an example fail, but forgets that by the next task:
    # only the capability store can carry the lesson forward.
    return solution(prompt, knows="counts from 1" in prompt or "Your previous solution" in prompt)


def make_life(**sleep):
    return Life(Scripted(brain), QuirkLib(), AgentConfig(candidates=1, rounds=1),
                SleepConfig(max_themes=1, dreams_per_theme=6, **sleep), families=["rows"], seed=1)


def test_a_night_of_dreaming_makes_the_next_day_better():
    life = make_life()
    day0 = life.wake(0, 8)
    night = life.sleep_night(0)
    day1 = life.wake(1, 8)
    assert day0.first_try <= 0.25
    assert night.trusted >= 4 and night.admitted, night
    assert day1.first_try >= 0.75, (day1, night)


def test_learning_survives_with_memory_off_on_unseen_domains():
    life = make_life()
    life.wake(0, 8)
    life.sleep_night(0)
    held = life.evaluate("heldout", 8, seed=5, memory_on=False, families=["rows"])
    assert held["first_try"] >= 0.75 and not held["memory_on"]


def test_without_sleep_nothing_improves():
    life = make_life(mode="none")
    life.wake(0, 8)
    life.sleep_night(0)
    assert life.wake(1, 8).first_try <= 0.25
    assert not life.store.cards


def test_dreams_whose_answers_never_agree_are_not_trusted():
    world = QuirkLib()
    bad = DREAM.format(plural="kites", which="first", field="wind", slice="table[:n+1]")
    task = world.compile_dream(re.search(r"```python\n(.*?)```", bad, re.S).group(1), "d", 1)
    assert not isinstance(task, str)
    assert not world.check(task, "def solve(table, n):\n    return table.rows(1, n)\n").passed


def test_dream_compiler_rejects_bad_dreams():
    world = QuirkLib()
    assert world.compile_dream("import qk\nPROMPT='x'", "d", 1) == "reference must not use qk"
    assert isinstance(world.compile_dream("PROMPT = 1/0", "d", 1), str)
    same = ('PROMPT = "`table` is a qk.Table. Return how many records it has, always."\n'
            'KINDS = {"table": "Table"}\n'
            'def make_case(rng):\n    return {"table": [{"a": 1}]}\n'
            'def reference(table):\n    return len(table)\n')
    assert world.compile_dream(same, "d", 1) == "every case has the same answer"


def test_critic_learns_to_tell_good_code_from_bad():
    good = "def solve(table, n):\n    return table.rows(1, n)\n"
    bad = "def solve(table, n):\n    return table.rows(0, n)\n"
    data = [(f"first n of {i}", good, True) for i in range(10)] + [(f"first n of {i}", bad, False) for i in range(10)]
    critic = Critic()
    assert critic.predict("p", good) == 0.5
    critic.fit(data)
    assert critic.predict("first n of 99", good) > 0.7 > 0.3 > critic.predict("first n of 99", bad)


def test_router_sends_cards_only_to_matching_tasks():
    store = CapabilityStore()
    centroid = featurize("`table` is a qk.Table of crates. Return the first `n` crates as a list of records.")
    store.add(Card("c", "t", LESSON, "strategy", centroid, 0))
    assert store.for_task("`table` is a qk.Table of books. Return the first `n` books as a list of records.")
    assert not store.for_task("`dates` is a list of qk.Date dates. Return how many fall in month `m`.")


def test_store_round_trips():
    store = CapabilityStore()
    store.add(Card("c", "t", LESSON, "strategy", np.ones(1024, dtype=np.float32), 0))
    with tempfile.TemporaryDirectory() as tmp:
        store.save(Path(tmp))
        again = CapabilityStore.load(Path(tmp))
    assert again.cards[0].text == LESSON and again.cards[0].centroid.shape == (1024,)


def test_salience_ranks_failure_above_success():
    def exp(passed, first):
        return Experience("t", "rows", "p", "def solve():", "", [Attempt("c", 0.5, first, first, "f"),
                                                                 Attempt("c", 0.5, passed, passed, "f")])
    ok, struggled, failed = exp(True, True), exp(True, False), exp(False, False)
    salience.tag_day([ok, struggled, failed], max_rounds=2)
    assert ok.salience < struggled.salience < failed.salience
