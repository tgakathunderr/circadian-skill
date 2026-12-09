"""PythonWorld: the world any agent brings with it.

QuirkLib is a laboratory. PythonWorld is what Circadian uses inside someone else's agent: the agent's
own experiences supply the themes, and dreams are Python problems checked in a sandbox. If the agent
works with a library of its own (an SDK, an internal API client, a codebase module), name it and its
files are placed beside every solution, so dreams exercise the real behaviour. The dream's reference
answer may not import that library: the truth then comes from two independent routes (plain Python
written by the dreamer, the real library driven by the agent), exactly as in QuirkLib.
"""

from __future__ import annotations

import ast
import json
from pathlib import Path

from .base import Outcome, Task, World
from .sandbox import run_python

CASES_PER_TASK = 4

NORMALIZE = '''
def normalize(value):
    """Plain JSON data: tuples and sets become lists, keys become strings, other objects their repr."""
    if isinstance(value, bool) or value is None or isinstance(value, (int, str)):
        return value
    if isinstance(value, float):
        return round(value, 6)
    if isinstance(value, dict):
        return {str(k): normalize(v) for k, v in value.items()}
    if isinstance(value, (set, frozenset)):
        return sorted((normalize(v) for v in value), key=repr)
    if isinstance(value, (list, tuple)):
        return [normalize(v) for v in value]
    return repr(value)
'''

RUNNER = """import json, sys
sys.path.insert(0, ".")
""" + NORMALIZE + """
cases = json.load(open("cases.json", encoding="utf-8"))
out = []
try:
    import solution
    solve = solution.solve
except Exception as exc:
    json.dump({"import_error": f"{type(exc).__name__}: {exc}"}, open("results.json", "w"))
    raise SystemExit(0)
for case in cases:
    try:
        out.append({"ok": True, "value": normalize(solve(**case))})
    except Exception as exc:
        out.append({"ok": False, "error": f"{type(exc).__name__}: {exc}"})
json.dump({"results": out}, open("results.json", "w", encoding="utf-8"))
"""

DREAM_RUNNER = """import copy, json, random, sys
sys.path.insert(0, ".")
""" + NORMALIZE + """
try:
    import dream
    prompt = str(dream.PROMPT)
    rng = random.Random(SEED)
    cases, expected = [], []
    for _ in range(N):
        case = json.loads(json.dumps(dream.make_case(rng)))
        cases.append(case)
        expected.append(normalize(dream.reference(**copy.deepcopy(case))))
    out = {"prompt": prompt, "cases": cases, "expected": expected}
except Exception as exc:
    out = {"error": f"{type(exc).__name__}: {exc}"}
json.dump(out, open("dream.json", "w", encoding="utf-8"))
"""

FORMAT = """Write each problem as one ```python block that defines exactly these three things:
PROMPT (what to compute, naming each argument of solve in backticks{uses}), make_case(rng) (returns a
dict from each argument to plain JSON data, varied so different cases have different answers) and
reference(...) (the correct answer, computed from that data in plain Python{without}).

This example only shows the format; your problem must be about the situation described above.
```python
PROMPT = "`shifts` is a list of [start, end] hours of work shifts. Return the total number of hours covered by at least one shift, counting overlaps once."
def make_case(rng):
    shifts = []
    for _ in range(rng.randint(2, 6)):
        start = rng.randint(0, 20)
        shifts.append([start, start + rng.randint(1, 6)])
    return {{"shifts": shifts}}
def reference(shifts):
    hours = set()
    for start, end in shifts:
        hours.update(range(start, end))
    return len(hours)
```"""


def _same(got, want, tol: float = 1e-4) -> bool:
    if isinstance(want, bool) or isinstance(got, bool):
        return got == want
    if isinstance(want, (int, float)) and isinstance(got, (int, float)):
        return abs(got - want) <= tol * max(1.0, abs(want))
    if isinstance(want, list) and isinstance(got, list):
        return len(want) == len(got) and all(_same(g, w, tol) for g, w in zip(got, want))
    if isinstance(want, dict) and isinstance(got, dict):
        return want.keys() == got.keys() and all(_same(got[k], want[k], tol) for k in want)
    return got == want


def _clip(text: str, limit: int) -> str:
    return text if len(text) <= limit else text[: limit - 5] + " ...]"


def _difference(want, got) -> str:
    if isinstance(want, list) and isinstance(got, list):
        if len(want) != len(got):
            return f"expected {len(want)} items, got {len(got)}"
        for i, (w, g) in enumerate(zip(want, got)):
            if not _same(g, w):
                return f"item {i} differs: expected {_clip(repr(w), 120)}, got {_clip(repr(g), 120)}"
    if type(want) is not type(got) and not (isinstance(want, (int, float)) and isinstance(got, (int, float))):
        return f"expected a {type(want).__name__}, got a {type(got).__name__}"
    return ""


def _imports(source: str) -> set[str]:
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return set()
    names = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names |= {a.name.split(".")[0] for a in node.names}
        elif isinstance(node, ast.ImportFrom) and node.module:
            names.add(node.module.split(".")[0])
    return names


def read_sources(paths: dict[str, str]) -> dict[str, str]:
    """Load library files for the sandbox: ``{"billing": "src/billing"}`` copies a package or a file."""
    files: dict[str, str] = {}
    for name, where in paths.items():
        path = Path(where)
        if path.is_dir():
            for file in sorted(path.rglob("*.py")):
                if "__pycache__" not in file.parts:
                    files[f"{name}/{file.relative_to(path).as_posix()}"] = file.read_text(encoding="utf-8")
        else:
            files[f"{name}.py"] = path.read_text(encoding="utf-8")
    return files


class PythonWorld(World):
    """A world of Python problems, optionally against the agent's own library."""

    name = "python"

    def __init__(self, doc: str = "", library: dict[str, str] | None = None, subject: str | None = None,
                 timeout: float = 10.0):
        self.doc = doc.strip()
        self.library = library or {}                            # sandbox path -> source
        self.forbid = sorted({p.split("/")[0].removesuffix(".py") for p in self.library})
        self.subject = subject or (", ".join(self.forbid) if self.forbid else "Python")
        self.timeout = timeout

    # ---- what the agent is told --------------------------------------------------------------
    def reference(self) -> str:
        if self.doc:
            return self.doc
        if self.forbid:
            return f"You can import: {', '.join(self.forbid)}."
        return "Plain Python 3 and its standard library."

    def system(self) -> str:
        uses = f" that uses {self.subject}" if self.forbid else ""
        return (f"You are a careful Python programmer. Write a function `solve`{uses}. Reply with one ```python "
                "code block holding the complete solution, imports included. Do not include example usage "
                "or tests.")

    def dream_format(self) -> str:
        uses = f", and saying where {self.subject} is used" if self.forbid else ""
        without = f", without {self.subject}" if self.forbid else ""
        return FORMAT.format(uses=uses, without=without)

    def skill_rules(self) -> str:
        if self.forbid:
            return f"Use only {self.subject} and the Python standard library, imports at the top."
        return "Use only the Python standard library."

    def tasks(self, split: str, n: int, seed: int, families=None) -> list[Task]:
        return []                     # the host agent's life supplies the experiences

    def example(self, task: Task) -> str:
        case = task.cases[task.visible_case]
        args = ", ".join(f"{k}={_clip(repr(v), 300)}" for k, v in case.items())
        return f"Example: solve({args})\nexpected result: {_clip(repr(task.expected[task.visible_case]), 300)}"

    # ---- dreams ------------------------------------------------------------------------------
    def compile_dream(self, source: str, task_id: str, seed: int, meta: dict | None = None) -> Task | str:
        used = _imports(source) & set(self.forbid)
        if used:
            return f"reference must not use {', '.join(sorted(used))}"
        main = DREAM_RUNNER.replace("SEED", str(int(seed))).replace("range(N)", f"range({CASES_PER_TASK})")
        result = run_python(main, {"dream.py": source}, timeout=self.timeout, read_back=("dream.json",))
        if "dream.json" not in result.files:
            return (result.stderr or "dream did not run").strip()[-300:]
        data = json.loads(result.files["dream.json"])
        if "error" in data:
            return data["error"]
        cases = data["cases"]
        if not cases or not all(isinstance(c, dict) and c for c in cases):
            return "make_case must return a non-empty dict of arguments"
        if len({json.dumps(e, sort_keys=True) for e in data["expected"]}) < 2:
            return "every case has the same answer"
        if len(data["prompt"]) < 20:
            return "prompt too short"
        names = list(cases[0])
        return Task(id=task_id, family=(meta or {}).get("theme", "dream"), split="dream", prompt=data["prompt"],
                    signature=f"def solve({', '.join(names)}):", cases=tuple(cases),
                    expected=tuple(data["expected"]), meta={**(meta or {}), "source": source})

    # ---- checking ----------------------------------------------------------------------------
    def run(self, task: Task, code: str, extra_files: dict[str, str] | None = None) -> list[dict] | str:
        files = {**self.library, **(extra_files or {}), "solution.py": code,
                 "cases.json": json.dumps(list(task.cases))}
        result = run_python(RUNNER, files, timeout=self.timeout, read_back=("results.json",))
        if result.timed_out:
            return "timed out"
        if "results.json" not in result.files:
            return (result.stderr or "no output").strip()[-600:]
        data = json.loads(result.files["results.json"])
        return data.get("import_error") or data["results"]

    def check(self, task: Task, code: str, extra_files: dict[str, str] | None = None) -> Outcome:
        results = self.run(task, code, extra_files)
        visible = task.visible_case
        if isinstance(results, str):
            return Outcome(False, 0.0, False, self._feedback(task, None, results), error=results)
        right = [r["ok"] and _same(r["value"], want) for r, want in zip(results, task.expected)]
        got = results[visible]
        hidden = [ok for i, ok in enumerate(right) if i != visible]
        note = "" if all(hidden) else f"{len(hidden) - sum(hidden)} of {len(hidden)} hidden cases also failed."
        error = None if got["ok"] else got["error"]
        feedback = self._feedback(task, got.get("value"), error, note)
        return Outcome(all(right), sum(right) / len(right), right[visible], feedback, error)

    def _feedback(self, task: Task, got, error, note: str = "") -> str:
        want = task.expected[task.visible_case]
        case = task.cases[task.visible_case]
        lines = ["Example:", _clip(", ".join(f"{k}={v!r}" for k, v in case.items()), 600),
                 f"expected: {_clip(repr(want), 300)}"]
        if error:
            lines.append(f"error: {error}")
        else:
            lines.append(f"got:      {_clip(repr(got), 300)}")
            diff = _difference(want, got)
            if diff:
                lines.append(f"difference: {diff}")
        if note:
            lines.append(note)
        return "\n".join(lines)
