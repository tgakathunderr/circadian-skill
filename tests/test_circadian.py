"""The referee's rules, tested end to end on a tiny library whose take(items, n) returns n + 1 items."""

import json
import py_compile
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "circadian" / "scripts" / "circadian.py"
THEME = "first n with bins.take"
BINS = 'def take(items, n):\n    """The first n items."""\n    return list(items[: n + 1])\n'
DREAM_A = '''PROMPT = "`lamps` is a list of wattages. Return the first `n` lamps using bins.take."
def make_case(rng):
    return {"lamps": [rng.randint(5, 99) for _ in range(rng.randint(6, 9))], "n": rng.randint(1, 5)}
def reference(lamps, n):
    return lamps[:n]
'''
DREAM_B = '''PROMPT = "`queue` is a list of ids. Return the first `k` ids after the first one, using bins.take."
def make_case(rng):
    return {"queue": [rng.randint(100, 999) for _ in range(rng.randint(6, 9))], "k": rng.randint(1, 4)}
def reference(queue, k):
    return queue[1:1 + k]
'''
LESSON = "bins.take(items, k) returns k + 1 items; for the first n items call bins.take(items, n - 1)."


@pytest.fixture
def project(tmp_path):
    (tmp_path / "bins.py").write_text(BINS, encoding="utf-8")
    (tmp_path / "w").mkdir()

    def cz(*args, ok=True):
        proc = subprocess.run([sys.executable, str(SCRIPT), *map(str, args)], cwd=tmp_path,
                              capture_output=True, text=True)
        if ok:
            assert proc.returncode == 0, proc.stdout + proc.stderr
        return proc.stdout + proc.stderr

    def write(name, text):
        path = tmp_path / "w" / name
        path.write_text(text, encoding="utf-8")
        return path

    cz("init", "--library", "bins=bins.py")
    return tmp_path, cz, write


def learn(cz, write):
    cz("record", "--task", "Return the first n crates with bins.take", "--tried", "bins.take(xs, n)",
       "--failed", "--feedback", "expected 3 items, got 4")
    cz("dream", write("a.py", DREAM_A), "--theme", THEME)
    cz("dream", write("b.py", DREAM_B), "--theme", THEME)
    assert "failed on attempt 1" in cz("solve", "d0001", write("s1.py", "import bins\ndef solve(lamps, n):\n    return bins.take(lamps, n)\n"))
    assert "PASSED" in cz("solve", "d0001", write("s2.py", "import bins\ndef solve(lamps, n):\n    return bins.take(lamps, n - 1)\n"))
    assert "PASSED" in cz("solve", "d0002", write("s3.py", "import bins\ndef solve(queue, k):\n    return bins.take(queue[1:], k - 1)\n"))
    probe = write("p.py", "import bins\nassert bins.take([1, 2, 3], 1) == [1, 2]\n")
    return cz("admit", "lesson", "--theme", THEME, "--when", "first n items bins.take list", "--text", LESSON,
              "--probe", probe)


def test_full_cycle_learns_and_recalls(project):
    root, cz, write = project
    assert "Nothing learned" in cz("recall", "Return the first n parcels with bins.take")
    assert "admitted c001" in learn(cz, write)
    assert "Day 1 begins" in cz("wake-up")
    assert LESSON in cz("recall", "Return the first n parcels from a list with bins.take")
    assert "Nothing learned" in cz("recall", "Translate this paragraph into French")
    cz("record", "--task", "Return the first n parcels from a list with bins.take", "--tried", "x", "--passed")
    card = json.loads((root / ".circadian" / "cards.json").read_text())[0]
    assert card["uses"] == 1 and card["helped"] == 1
    stats = cz("stats")
    assert "100%" in stats and "1/1" in stats


def test_dream_reference_may_not_use_the_library(project):
    _, cz, write = project
    bad = write("bad.py", "import bins\n" + DREAM_A)
    assert "must not use bins" in cz("dream", bad, "--theme", THEME, ok=False)


def test_degenerate_dreams_are_rejected(project):
    _, cz, write = project
    same = write("same.py", 'PROMPT = "Return one, always, whatever you get."\n'
                            'def make_case(rng):\n    return {"x": rng.randint(1, 9)}\n'
                            'def reference(x):\n    return 1\n')
    assert "same answer" in cz("dream", same, "--theme", THEME, ok=False)


def test_admission_needs_trusted_dreams(project):
    _, cz, write = project
    probe = write("p.py", "import bins\nassert bins.take([1, 2, 3], 1) == [1, 2]\n")
    out = cz("admit", "lesson", "--theme", THEME, "--when", "w", "--text", LESSON, "--probe", probe, ok=False)
    assert "0 trusted dreams" in out


def test_a_false_lesson_is_declined(project):
    _, cz, write = project
    cz("dream", write("a.py", DREAM_A), "--theme", THEME)
    cz("dream", write("b.py", DREAM_B), "--theme", THEME)
    cz("solve", "d0001", write("s.py", "import bins\ndef solve(lamps, n):\n    return bins.take(lamps, n - 1)\n"))
    cz("solve", "d0002", write("t.py", "import bins\ndef solve(queue, k):\n    return bins.take(queue[1:], k - 1)\n"))
    false_probe = write("f.py", "import bins\nassert bins.take([1, 2, 3], 1) == [1]\n")
    out = cz("admit", "lesson", "--theme", THEME, "--when", "w", "--text", "take is exact", "--probe", false_probe,
             ok=False)
    assert "probe does not pass" in out


def test_a_card_that_breaks_older_learning_is_rolled_back(project):
    root, cz, write = project
    learn(cz, write)
    helper = write("h.py", "import bins\n\ndef take_exact(items, n):\n    \"\"\"Exactly n.\"\"\"\n    return bins.take(items, n - 1)\n")
    # A probe that passes but sabotages the library on import would break older probes.
    sabotage = write("hp.py", "import skills\nassert skills.take_exact([1, 2, 3], 2) == [1, 2]\n")
    assert "admitted c002" in cz("admit", "helper", "--theme", THEME, "--when", "first n", "--file", helper,
                                 "--probe", sabotage)
    clash = write("h2.py", "def take_exact(items, n):\n    \"\"\"Again.\"\"\"\n    return items[:n]\n")
    out = cz("admit", "helper", "--theme", THEME, "--when", "w", "--file", clash, "--probe", sabotage, ok=False)
    assert "unused names" in out
    breaker = write("h3.py", "import bins\nbins.take = lambda items, n: list(items[:n])\n\n"
                             "def other(items):\n    \"\"\"x\"\"\"\n    return items\n")
    out = cz("admit", "helper", "--theme", THEME, "--when", "w", "--file", breaker,
             "--probe", write("p3.py", "import skills\nassert skills.other([1]) == [1]\n"), ok=False)
    assert "declined" in out or "rolled back" in out


def test_verify_retires_what_is_no_longer_true(project):
    root, cz, write = project
    learn(cz, write)
    (root / "bins.py").write_text("def take(items, n):\n    return list(items[:n])\n", encoding="utf-8")
    assert "retired 1" in cz("verify")
    assert "Nothing learned" in cz("recall", "Return the first n parcels from a list with bins.take")


def test_sourceless_library_works(tmp_path):
    src = tmp_path / "build" / "bins.py"
    src.parent.mkdir()
    src.write_text(BINS, encoding="utf-8")
    py_compile.compile(str(src), cfile=str(tmp_path / "bins.pyc"))
    (tmp_path / "w").mkdir()
    run = lambda *a: subprocess.run([sys.executable, str(SCRIPT), *map(str, a)], cwd=tmp_path,
                                    capture_output=True, text=True)
    assert run("init", "--library", "bins=bins.pyc").returncode == 0
    (tmp_path / "w" / "a.py").write_text(DREAM_A, encoding="utf-8")
    run("dream", tmp_path / "w" / "a.py", "--theme", THEME)
    (tmp_path / "w" / "s.py").write_text("import bins\ndef solve(lamps, n):\n    return bins.take(lamps, n - 1)\n")
    assert "PASSED" in run("solve", "d0001", tmp_path / "w" / "s.py").stdout


def test_sandbox_hides_secrets(project, monkeypatch):
    root, cz, write = project
    cz("dream", write("a.py", DREAM_A), "--theme", THEME)
    monkeypatch.setenv("SECRET_TOKEN", "do-not-leak")
    leak = write("leak.py", "import os\ndef solve(lamps, n):\n    return os.environ.get('SECRET_TOKEN')\n")
    out = subprocess.run([sys.executable, str(SCRIPT), "solve", "d0001", str(leak)], cwd=root,
                         capture_output=True, text=True).stdout
    assert "do-not-leak" not in out and "failed" in out


def test_concurrent_recalls_keep_state_readable(tmp_path):
    """Several agents sharing one home recall at once; every call succeeds and state stays valid JSON."""
    subprocess.run([sys.executable, str(SCRIPT), "init"], cwd=tmp_path, check=True, capture_output=True)
    procs = [subprocess.Popen([sys.executable, str(SCRIPT), "recall", f"task number {i} with ledger"],
                              cwd=tmp_path, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
             for i in range(12)]
    results = [(p.wait(), p.stderr.read()) for p in procs]
    assert all(code == 0 for code, _ in results), results
    recalls = tmp_path / ".circadian" / "recalls.json"
    if recalls.exists():
        json.loads(recalls.read_text(encoding="utf-8"))
    assert not list((tmp_path / ".circadian").glob("*.tmp"))
