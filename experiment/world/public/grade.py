"""Grader for tally tasks.

Usage:
  python grade.py check TASK_ID SOLUTION.py
  python grade.py score SPLIT SOLUTIONS_DIR
"""

import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

PUBLIC = Path(__file__).resolve().parent
CASES_FILE = PUBLIC.parent / "sealed" / "cases.json"
TASKS_DIR = PUBLIC / "tasks"
TIMEOUT = 10
MARK = "@@tally-grade-result@@"
TOL = 1e-6

RUNNER = r'''
import sys, json, importlib.util, traceback
pub, sol, mark = sys.argv[1], sys.argv[2], sys.argv[3]
data = json.loads(sys.stdin.read())
sys.path.insert(0, pub)
try:
    import tally
    def build(v):
        if isinstance(v, dict) and "$tally" in v:
            return getattr(tally, v["$tally"])(v["data"])
        return v
    args = {k: build(v) for k, v in data.items()}
    spec = importlib.util.spec_from_file_location("solution", sol)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    out = {"ok": True, "value": mod.solve(**args)}
except BaseException as e:
    tb = traceback.format_exc().strip().splitlines()
    out = {"ok": False, "error": "\n".join(tb[-8:])}
try:
    text = json.dumps(out)
except (TypeError, ValueError):
    out["value"] = "<not JSON-serializable: " + repr(out.get("value"))[:200] + ">"
    text = json.dumps(out)
sys.stdout.flush()
print(mark + text)
'''


def load_cases():
    if not CASES_FILE.exists():
        sys.exit("grader data not found")
    return json.loads(CASES_FILE.read_text(encoding="utf-8"))


def load_split(split):
    path = TASKS_DIR / f"{split}.json"
    if not path.exists():
        sys.exit(f"unknown split {split!r}")
    return json.loads(path.read_text(encoding="utf-8"))


def same(a, b):
    if isinstance(a, bool) or isinstance(b, bool):
        return type(a) is type(b) and a == b
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return abs(a - b) <= TOL
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(same(x, y) for x, y in zip(a, b))
    if isinstance(a, dict) and isinstance(b, dict):
        return a.keys() == b.keys() and all(same(a[k], b[k]) for k in a)
    return a == b


def run_case(solution, args):
    cmd = [sys.executable, "-I", "-c", RUNNER, str(PUBLIC), str(Path(solution).resolve()), MARK]
    try:
        proc = subprocess.run(cmd, input=json.dumps(args), capture_output=True, text=True,
                              timeout=TIMEOUT, encoding="utf-8", errors="replace")
    except subprocess.TimeoutExpired:
        return {"ok": False, "error": f"timed out after {TIMEOUT}s"}, ""
    lines = proc.stdout.splitlines()
    result_lines = [ln for ln in lines if ln.startswith(MARK)]
    printed = "\n".join(ln for ln in lines if not ln.startswith(MARK))
    if not result_lines:
        err = proc.stderr.strip().splitlines()[-8:]
        return {"ok": False, "error": "solution process failed\n" + "\n".join(err)}, printed
    return json.loads(result_lines[-1][len(MARK):]), printed


def passes(result, expected):
    return result["ok"] and same(result["value"], expected)


def cmd_check(task_id, solution):
    test_ids = {t["id"] for t in load_split("test")} if (TASKS_DIR / "test.json").exists() else set()
    if task_id.startswith("test") or task_id in test_ids:
        print("test tasks cannot be checked")
        return 2
    cases = load_cases()
    if task_id not in cases:
        print(f"unknown task id {task_id!r}")
        return 2
    if not Path(solution).is_file():
        print(f"solution file not found: {solution}")
        return 2
    task = next(t for t in load_split(cases[task_id]["split"]) if t["id"] == task_id)
    hidden = cases[task_id]["cases"]
    with ThreadPoolExecutor(max_workers=6) as pool:
        results = list(pool.map(lambda c: run_case(solution, c["args"]), hidden))
    (vis, printed), rest = results[0], results[1:]
    vis_ok = passes(vis, hidden[0]["expected"])
    print(f"Task {task_id}")
    print("Visible case input:")
    for name, desc in task["example"]["args"].items():
        print(f"  {name} = {desc}")
    print(f"Expected: {json.dumps(hidden[0]['expected'])}")
    if vis["ok"]:
        print(f"Got:      {json.dumps(vis['value'])}")
    else:
        print("Error:\n  " + vis["error"].replace("\n", "\n  "))
    if printed.strip():
        print("Output printed by solution (visible case):\n" + printed[-2000:])
    hidden_fail = sum(1 for (r, _), c in zip(rest, hidden[1:]) if not passes(r, c["expected"]))
    print(f"Visible case: {'PASS' if vis_ok else 'FAIL'}")
    print(f"Hidden cases: {hidden_fail} of {len(rest)} failed")
    ok = vis_ok and hidden_fail == 0
    print(f"Result: {'PASS' if ok else 'FAIL'}")
    return 0 if ok else 1


def task_passes(task_id, sol, hidden):
    if not sol.is_file():
        return False
    return all(passes(run_case(sol, c["args"])[0], c["expected"]) for c in hidden)


def cmd_score(split, sol_dir):
    tasks = load_split(split)
    cases = load_cases()
    sol_dir = Path(sol_dir)
    with ThreadPoolExecutor(max_workers=8) as pool:
        futures = {t["id"]: pool.submit(task_passes, t["id"], sol_dir / f"{t['id']}.py",
                                        cases[t["id"]]["cases"]) for t in tasks}
        result = {tid: f.result() for tid, f in futures.items()}
    print(json.dumps(result, indent=1))
    print(f"summary: {split} {sum(result.values())}/{len(result)} passed")
    return 0


def main(argv):
    if len(argv) == 4 and argv[1] == "check":
        return cmd_check(argv[2], argv[3])
    if len(argv) == 4 and argv[1] == "score":
        return cmd_score(argv[2], argv[3])
    print(__doc__.strip())
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
