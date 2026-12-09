"""QuirkLib: the first Circadian world. Coding tasks against a library with hidden quirks."""

from __future__ import annotations

import json
import random
from pathlib import Path

from ..base import Outcome, Task, World
from ..sandbox import run_python
from . import harness
from .tasks import DOMAINS, FAMILIES, HELDOUT_DOMAINS, TEMPLATES, TRAIN_DOMAINS, _combo_templates, dom

HERE = Path(__file__).parent
CASES_PER_TASK = 4
_QK = (HERE / "qk.py").read_text(encoding="utf-8")
_HARNESS = (HERE / "harness.py").read_text(encoding="utf-8")

REFERENCE = """qk (QuirkLib) reference
- qk.Table(records): ordered records (dicts). len(table) is the number of records.
    table.rows(start, end) -> list of the records from start to end.
    table.column(name) -> list of that field's values, in order.
- qk.Store(records): a record store.
    qk.fetch(store, where=None, complete=False) -> records in the store whose fields match every item of `where` (a dict).
- qk.Thing: an object with .name. qk.measure(thing, quantity) -> the thing's quantity; quantity is "length", "mass" or "duration".
- qk.Counter(counts=None): counts by key.
    counter.add(key, n=1) -> the counter with key added.
    counter.count(key) -> int.  counter.most_common(k=None) -> list of [key, count], largest first, ties by key.
- qk.Registry(mapping): registry.lookup(key) -> the value stored for key, or qk.MISSING.
- qk.date(text) -> a qk.Date with .year, .month, .day, from "YYYY-MM-DD".
"""

RAW_KINDS = """Input kinds (how each argument is built from raw JSON data):
- "raw": passed as is.
- "Table": list of record dicts -> qk.Table.      - "Store": list of record dicts -> qk.Store.
- "Things": list of {"name", "length" (metres), "mass" (kilograms), "duration" (minutes)} -> list of qk.Thing.
- "Counter": dict key -> count -> qk.Counter.     - "Registry": dict -> qk.Registry.
- "ThingRegistry": dict name -> thing dict -> qk.Registry of qk.Thing.
- "Dates": list of "YYYY-MM-DD" -> list of qk.Date. - "DateRegistry": dict name -> "YYYY-MM-DD" -> qk.Registry of qk.Date.
"""

RUNNER = """import json, sys
sys.path.insert(0, ".")
import harness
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
        args = {name: harness.build(spec) for name, spec in case.items()}
        out.append({"ok": True, "value": harness.normalize(solve(**args))})
    except Exception as exc:
        out.append({"ok": False, "error": f"{type(exc).__name__}: {exc}"})
json.dump({"results": out}, open("results.json", "w", encoding="utf-8"))
"""


DREAM_RUNNER = """import copy, json, random, sys
sys.path.insert(0, ".")
import harness
try:
    import dream
    kinds = dict(dream.KINDS)
    prompt = str(dream.PROMPT)
    rng = random.Random(SEED)
    cases, expected = [], []
    for _ in range(N):
        raw = dream.make_case(rng)
        case = {name: raw[name] for name in kinds}
        for name, kind in kinds.items():
            harness.build([kind, copy.deepcopy(case[name])])
        cases.append(case)
        expected.append(harness.normalize(dream.reference(**copy.deepcopy(case))))
    out = {"prompt": prompt, "kinds": kinds, "cases": cases, "expected": expected}
except Exception as exc:
    out = {"error": f"{type(exc).__name__}: {exc}"}
json.dump(out, open("dream.json", "w", encoding="utf-8"))
"""


def _clip(text: str, limit: int) -> str:
    return text if len(text) <= limit else text[: limit - 5] + " ...]"


def _difference(want, got) -> str:
    """A short description of how a result differs, as a test runner would report it."""
    if harness.same(got, want):
        return ""
    if isinstance(want, list) and isinstance(got, list):
        if len(want) != len(got):
            return f"expected {len(want)} items, got {len(got)}"
        for i, (w, g) in enumerate(zip(want, got)):
            if not harness.same(g, w):
                return f"item {i} differs: expected {_clip(repr(w), 120)}, got {_clip(repr(g), 120)}"
    if type(want) is not type(got) and not (isinstance(want, (int, float)) and isinstance(got, (int, float))):
        return f"expected a {type(want).__name__}, got a {type(got).__name__}"
    return ""


def _jsonable(value):
    return json.loads(json.dumps(value))


def show_input(case: dict) -> str:
    """How case inputs are shown to the agent: as the qk objects it receives."""
    parts = []
    for name, (kind, raw) in case.items():
        if kind == "raw":
            parts.append(f"{name} = {raw!r}")
        elif kind == "Things":
            parts.append(f"{name} = [qk.Thing named {', '.join(repr(t['name']) for t in raw)}]")
        elif kind in ("Dates",):
            parts.append(f"{name} = [{', '.join(f'qk.date({d!r})' for d in raw)}]")
        elif kind == "ThingRegistry":
            parts.append(f"{name} = qk.Registry of qk.Thing for {sorted(raw)!r}")
        elif kind == "DateRegistry":
            parts.append(f"{name} = qk.Registry({{{', '.join(f'{k!r}: qk.date({v!r})' for k, v in raw.items())}}})")
        else:
            parts.append(f"{name} = qk.{kind}({raw!r})")
    return "\n".join(parts)


SYSTEM = ("You are a careful Python programmer. Write a function `solve` that uses the qk library. "
          "Reply with one ```python code block holding the complete solution, imports included. "
          "Do not include example usage or tests.")

DREAM_FORMAT = """Write each problem as one ```python block that defines exactly these four things:
PROMPT (what to compute, naming each argument in backticks with its qk type), KINDS (the input kind
of each argument of solve, in order), make_case(rng) (returns a dict from each argument to raw JSON
data, varied so different cases have different answers) and reference(...) (the correct answer,
computed from the raw data in plain Python, without qk).

This example only shows the format; your problem must be about the situation described above.
```python
PROMPT = "`registry` is a qk.Registry mapping tool names to their weight in grams, and `names` a list of tool names. Return the names whose weight is above `limit`, in order, ignoring unknown names."
KINDS = {"registry": "Registry", "names": "raw", "limit": "raw"}
def make_case(rng):
    tools = ["saw", "drill", "file", "plane", "rasp", "awl"]
    registry = {t: rng.randint(50, 900) for t in tools if rng.random() < 0.7}
    return {"registry": registry, "names": rng.sample(tools, 4), "limit": rng.randint(100, 600)}
def reference(registry, names, limit):
    return [n for n in names if n in registry and registry[n] > limit]
```"""


class QuirkLib(World):
    name = "quirklib"
    subject = "qk"

    def system(self) -> str:
        return SYSTEM

    def dream_format(self) -> str:
        return DREAM_FORMAT

    def skill_header(self) -> str:
        return "import qk\n"

    def skill_rules(self) -> str:
        return "Use only qk and the Python standard library, and `import qk` at the top."

    def reference(self) -> str:
        return REFERENCE

    def raw_kinds(self) -> str:
        return RAW_KINDS

    # ---- task generation -------------------------------------------------------------------
    def make_task(self, family: str, index: int, domain: str, seed: int, split: str) -> Task:
        d = dom(domain)
        templates = _combo_templates(d) if family == "combo" else TEMPLATES[family](d)
        prompt, kinds, make_case, reference = templates[index % len(templates)]
        rng = random.Random(seed)
        cases, expected = [], []
        for _ in range(CASES_PER_TASK):
            raw = make_case(rng)
            cases.append({name: [kinds[name], raw[name]] for name in kinds})
            expected.append(_jsonable(harness.normalize(reference(**raw))))
        signature = f"def solve({', '.join(kinds)}):"
        return Task(id=f"{split}-{family}{index % len(templates)}-{domain}-{seed}", family=family, split=split,
                    prompt=prompt, signature=signature, cases=tuple(_jsonable(cases)), expected=tuple(expected),
                    meta={"domain": domain, "template": f"{family}{index % len(templates)}"})

    def tasks(self, split: str, n: int, seed: int, families: list[str] | None = None) -> list[Task]:
        """``split`` is "train" (train domains), "heldout" (new domains) or "combo" (new domains, two quirks)."""
        rng = random.Random(f"{split}-{seed}")
        families = families or FAMILIES
        domains = TRAIN_DOMAINS if split == "train" else HELDOUT_DOMAINS
        out = []
        for i in range(n):
            family = "combo" if split == "combo" else families[i % len(families)]
            out.append(self.make_task(family, rng.randrange(1000), rng.choice(domains),
                                      rng.randrange(10**9), split))
        rng.shuffle(out)
        return out

    def task_from_raw(self, task_id: str, prompt: str, kinds: dict, raw_cases: list, expected: list,
                      split: str = "dream", meta: dict | None = None) -> Task:
        """Build a task (a dream) from raw cases and their expected outputs."""
        cases = [{name: [kinds[name], raw[name]] for name in kinds} for raw in raw_cases]
        return Task(id=task_id, family=(meta or {}).get("theme", "dream"), split=split, prompt=prompt,
                    signature=f"def solve({', '.join(kinds)}):", cases=tuple(_jsonable(cases)),
                    expected=tuple(_jsonable(expected)), meta=meta or {})

    def compile_dream(self, source: str, task_id: str, seed: int, meta: dict | None = None) -> Task | str:
        """Turn a dreamed problem (PROMPT, KINDS, make_case, reference) into a checkable task.

        The reference must compute the answer from raw data without qk, so the truth never depends on
        the agent's beliefs about the library. Returns an error string if the dream is unusable.
        """
        if "import qk" in source or "from qk" in source:
            return "reference must not use qk"
        main = DREAM_RUNNER.replace("SEED", str(seed)).replace("range(N)", f"range({CASES_PER_TASK})")
        result = run_python(main, {"qk.py": _QK, "harness.py": _HARNESS, "dream.py": source},
                            timeout=10.0, read_back=("dream.json",))
        if "dream.json" not in result.files:
            return (result.stderr or "dream did not run").strip()[-300:]
        data = json.loads(result.files["dream.json"])
        if "error" in data:
            return data["error"]
        known = {"raw", "Table", "Store", "Things", "Counter", "Registry", "ThingRegistry", "Dates",
                 "DateRegistry"}
        if not data["kinds"] or set(data["kinds"].values()) - known:
            return f"unknown kinds {data['kinds']}"
        if set(data["kinds"].values()) == {"raw"}:
            return "dream does not involve qk"
        if len({json.dumps(e, sort_keys=True) for e in data["expected"]}) < 2:
            return "every case has the same answer"
        if len(data["prompt"]) < 20:
            return "prompt too short"
        return self.task_from_raw(task_id, data["prompt"], data["kinds"], data["cases"], data["expected"],
                                  split="dream", meta={**(meta or {}), "source": source})

    # ---- checking ----------------------------------------------------------------------------
    def run(self, task: Task, code: str, timeout: float = 10.0,
            extra_files: dict[str, str] | None = None) -> list[dict] | str:
        files = {**(extra_files or {}), "qk.py": _QK, "harness.py": _HARNESS,
                 "solution.py": code, "cases.json": json.dumps(list(task.cases))}
        result = run_python(RUNNER, files, timeout=timeout, read_back=("results.json",))
        if result.timed_out:
            return "timed out"
        if "results.json" not in result.files:
            return (result.stderr or "no output").strip()[-600:]
        data = json.loads(result.files["results.json"])
        if "import_error" in data:
            return data["import_error"]
        return data["results"]

    def check(self, task: Task, code: str, extra_files: dict[str, str] | None = None) -> Outcome:
        results = self.run(task, code, extra_files=extra_files)
        visible = task.visible_case
        if isinstance(results, str):
            return Outcome(False, 0.0, False, self._feedback(task, None, results), error=results)
        right = [r["ok"] and harness.same(r["value"], want) for r, want in zip(results, task.expected)]
        got = results[visible]
        shown = got.get("value") if got["ok"] else None
        error = None if got["ok"] else got["error"]
        hidden = [ok for i, ok in enumerate(right) if i != visible]
        note = "" if all(hidden) else f"{len(hidden) - sum(hidden)} of {len(hidden)} hidden cases also failed."
        feedback = self._feedback(task, shown, error, note)
        return Outcome(all(right), sum(right) / len(right), right[visible], feedback, error)

    def _feedback(self, task: Task, got, error, note: str = "") -> str:
        want = task.expected[task.visible_case]
        lines = ["Example:", _clip(show_input(task.cases[task.visible_case]), 600),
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

    def example(self, task: Task) -> str:
        """The visible case, as the agent sees it before trying."""
        return "\n".join(["Example:", show_input(task.cases[task.visible_case]),
                          f"expected result: {task.expected[task.visible_case]!r}"])


__all__ = ["QuirkLib", "DOMAINS", "FAMILIES", "REFERENCE"]
