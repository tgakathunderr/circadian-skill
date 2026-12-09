"""Circadian inside someone else's agent: a host records its own failures, sleeps, and recalls a lesson.

The host works with a tiny library, ``bins``, whose ``take(items, n)`` quietly returns n + 1 items.
The scripted model writes naive code unless its prompt carries the lesson a night must produce.
"""

import itertools
import json
import tempfile
from pathlib import Path

from circadian import Mind
from circadian.cli import main
from circadian.llm import Scripted
from circadian.worlds import PythonWorld
from circadian.worlds.python_world import read_sources

BINS = '''def take(items, n):
    """The first n items."""
    return list(items[: n + 1])
'''

LESSON = "bins.take(items, k) returns k + 1 items, so the first n items are bins.take(items, n - 1)."
NOUNS = ["crates", "lamps", "kites", "boats", "bells", "drums", "masks", "ropes", "seeds", "tiles",
         "vases", "wheels", "anchors", "barrels", "candles", "ladders"]

DREAM = '''```python
PROMPT = "`xs` is a list of {noun}. Return the first `n` {noun} using bins.take."
def make_case(rng):
    return {{"xs": [rng.randint(1, 99) for _ in range(rng.randint(6, 9))], "n": rng.randint(1, 5)}}
def reference(xs, n):
    return xs[:n]
```'''

NAIVE = "```python\nimport bins\ndef solve(xs, n):\n    return bins.take(xs, n)\n```"
RIGHT = "```python\nimport bins\ndef solve(xs, n):\n    return bins.take(xs, n - 1)\n```"


def make_brain():
    nouns = itertools.cycle(NOUNS)

    def brain(prompt: str, system) -> str:
        if "You are dreaming" in prompt:
            return DREAM.format(noun=next(nouns))
        if "name the general skill" in prompt:
            return "Taking the first n items of a list with bins.take."
        if "Write one or two short lessons" in prompt:
            return LESSON
        if "Write one reusable helper" in prompt:
            return "no helper"
        return RIGHT if ("n - 1" in prompt or "Your previous solution" in prompt) else NAIVE
    return brain


def make_project(tmp: Path) -> Mind:
    (tmp / "bins.py").write_text(BINS, encoding="utf-8")
    return Mind.create(tmp / ".circadian", library={"bins": "bins.py"}, themes=1, dreams=6, candidates=1,
                       rounds=1)


def record_bad_day(mind: Mind) -> None:
    for noun in ("parcels", "letters", "orders"):
        mind.record(f"`xs` is a list of {noun}. Return the first `n` {noun} using bins.take.",
                    NAIVE, passed=False, feedback="expected 3 items, got 4")


def test_python_world_checks_against_the_real_library():
    with tempfile.TemporaryDirectory() as tmp:
        (Path(tmp) / "bins.py").write_text(BINS, encoding="utf-8")
        world = PythonWorld(library=read_sources({"bins": str(Path(tmp) / "bins.py")}))
    source = DREAM.format(noun="cups").split("```python\n")[1].rstrip("`\n")
    task = world.compile_dream(source, "d", 1)
    assert not isinstance(task, str), task
    assert task.signature == "def solve(xs, n):"
    assert world.check(task, RIGHT.strip("`").removeprefix("python\n")).passed
    wrong = world.check(task, NAIVE.strip("`").removeprefix("python\n"))
    assert not wrong.passed and "difference" in wrong.feedback
    assert world.compile_dream("import bins\n" + source, "d", 1) == "reference must not use bins"
    assert world.subject == "bins" and "bins" in world.system()


def test_a_host_agent_learns_from_its_own_failures():
    with tempfile.TemporaryDirectory() as tmp:
        mind = make_project(Path(tmp))
        task = "`xs` is a list of parcels. Return the first `n` parcels using bins.take."
        assert mind.recall(task).text == ""
        record_bad_day(mind)
        report = mind.sleep(llm=Scripted(make_brain()))
        assert report.trusted >= 4 and report.admitted, report
        assert mind.settings.day == 1

        again = Mind(Path(tmp) / ".circadian")          # a fresh process reads the same mind
        found = again.recall("`xs` is a list of invoices. Return the first `n` invoices using bins.take.")
        assert "n - 1" in found.text and found.card_ids
        assert again.recall("Translate this paragraph into French.").text == ""
        exp = again.record("`xs` is a list of invoices. Return the first `n` invoices using bins.take.",
                           RIGHT, passed=True)
        assert exp.cards_used == found.card_ids
        assert again.store.cards[0].helped == 1


def test_sleep_with_nothing_journalled_is_a_quiet_night():
    with tempfile.TemporaryDirectory() as tmp:
        mind = make_project(Path(tmp))
        report = mind.sleep(llm=Scripted(make_brain()))
        assert report.dreams == 0 and mind.settings.day == 1


def test_imagination_journals_rehearsals():
    with tempfile.TemporaryDirectory() as tmp:
        mind = make_project(Path(tmp))
        lived = mind.imagine("taking the first n items with bins.take", n=2, llm=Scripted(make_brain()))
        assert len(lived) == 2 and all(e.imagined for e in lived)
        assert mind.status()["today"]["imagined"] == 2


def test_cli_round_trip(capsys):
    with tempfile.TemporaryDirectory() as tmp:
        home = str(Path(tmp) / ".circadian")
        (Path(tmp) / "bins.py").write_text(BINS, encoding="utf-8")
        assert main(["--home", home, "init", "--library", f"bins={Path(tmp) / 'bins.py'}"]) == 0
        assert main(["--home", home, "record", "--task", "first n crates with bins.take", "--tried", NAIVE,
                     "--failed", "--feedback", "expected 3 items, got 4", "--json"]) == 0
        assert main(["--home", home, "recall", "first n crates with bins.take"]) == 0
        assert main(["--home", home, "status"]) == 0
        out = capsys.readouterr().out
        assert "nothing learned applies" in out
        status = json.loads(out[out.index('{\n "home"'):])
        assert status["today"]["experiences"] == 1 and status["today"]["failed"] == 1
        assert main(["--home", str(Path(tmp) / "missing"), "status"]) == 2


def test_a_retried_success_is_not_recorded_as_its_own_failure():
    with tempfile.TemporaryDirectory() as tmp:
        mind = make_project(Path(tmp))
        exp = mind.record("first n crates with bins.take", RIGHT, passed=True, attempts=3,
                          feedback="expected 3 items, got 4")
        assert [a.passed for a in exp.attempts] == [False, False, True]
        assert exp.attempts[0].code != RIGHT and exp.attempts[-1].code == RIGHT
        assert exp.attempts[0].feedback == "expected 3 items, got 4"
        tried = mind.record("first n lamps with bins.take", RIGHT, passed=True, attempts=2, first_tried=NAIVE)
        assert tried.attempts[0].code == NAIVE and [NAIVE, False] in tried.pool


def test_a_recall_is_credited_once():
    with tempfile.TemporaryDirectory() as tmp:
        mind = make_project(Path(tmp))
        record_bad_day(mind)
        mind.sleep(llm=Scripted(make_brain()))
        task = "`xs` is a list of invoices. Return the first `n` invoices using bins.take."
        assert mind.recall(task).card_ids
        assert mind.record(task, RIGHT, passed=True).cards_used
        assert not mind.record(task, RIGHT, passed=True).cards_used
        assert mind.store.cards[0].uses == 1


def test_sandboxed_code_cannot_read_secrets(monkeypatch):
    from circadian.worlds.sandbox import run_python
    monkeypatch.setenv("GROQ_API_KEY", "secret-value")
    result = run_python("import os\nprint(os.environ.get('GROQ_API_KEY'))", {})
    assert result.stdout.strip() == "None"
