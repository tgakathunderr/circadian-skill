#!/usr/bin/env python3
"""Circadian: the honest, mechanical half of the skill. Standard library only; no network, no model.

The agent does the thinking (themes, dreams, solutions, lessons). This script keeps the journal and
the capability store, runs code in a sandbox, checks dreams, admits a card only with evidence, and
rolls back anything that breaks what was learned before.

    python circadian.py init [--library NAME=PATH ...]
    python circadian.py recall "TASK"
    python circadian.py record --task "TASK" --tried FILE|TEXT (--passed|--failed) [--attempts N] [--feedback TEXT]
    python circadian.py today
    python circadian.py dream FILE --theme THEME             # check a dreamed problem
    python circadian.py solve DREAM_ID FILE                  # rehearse: check a solution against it
    python circadian.py admit lesson --theme T --when W --text TEXT --probe FILE
    python circadian.py admit helper --theme T --when W --file FILE --probe FILE
    python circadian.py verify                               # re-run every probe; retire what is no longer true
    python circadian.py wake-up                              # end the night, start the next day
    python circadian.py status | stats
"""

from __future__ import annotations

import argparse
import ast
import json
import os
import random
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HOME_NAME = ".circadian"
CASES = 5
TIMEOUT = 20
MIN_TRUSTED = 2
STOP = set("""a an the and or of to in on for with by from at as is are be this that it its into than then
when what which how do does did can could should would will using use return returns given list lists
each every all any some your you our we i not no yes if else""".split())


# ---------------------------------------------------------------- storage
def find_home() -> Path:
    if os.environ.get("CIRCADIAN_HOME"):
        return Path(os.environ["CIRCADIAN_HOME"])
    here = Path.cwd()
    for folder in (here, *here.parents):
        if (folder / HOME_NAME / "state.json").exists():
            return folder / HOME_NAME
    return here / HOME_NAME


def load(home: Path, name: str, default):
    path = home / name
    if not path.exists():
        return default
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        if name == "recalls.json":          # bookkeeping only: never let it block recall or record
            return default
        raise


def save(home: Path, name: str, value) -> None:
    path = home / name
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f"{path.name}.{os.getpid()}.{time.monotonic_ns()}.tmp")   # unique per writer
    tmp.write_text(json.dumps(value, indent=1), encoding="utf-8")
    for attempt in range(20):
        try:
            tmp.replace(path)               # atomic; retried while another process holds the file
            return
        except PermissionError:
            time.sleep(0.05 * (attempt + 1))
    tmp.unlink(missing_ok=True)
    raise SystemExit(f"circadian: could not write {path}; another process kept it locked")


def lines(home: Path, name: str) -> list:
    path = home / name
    if not path.exists():
        return []
    return [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines() if x.strip()]


def append(home: Path, name: str, row: dict) -> None:
    with (home / name).open("a", encoding="utf-8") as f:
        f.write(json.dumps(row) + "\n")


def text_or_file(value: str | None) -> str:
    if not value:
        return ""
    if value == "-":
        return sys.stdin.read()
    path = Path(value)
    if len(value) < 260 and path.is_file():
        return path.read_text(encoding="utf-8")
    return value


def words(text: str) -> set[str]:
    return {w for w in re.findall(r"[a-z_][a-z0-9_]+", text.lower()) if len(w) > 2 and w not in STOP}


# ---------------------------------------------------------------- sandbox
def library_files(home: Path) -> dict[str, str | bytes]:
    """The project's libraries named at init, copied beside every run so checks use the real code.

    Source files and compiled ``.pyc`` files (sourceless libraries) are both supported."""
    state = load(home, "state.json", {})
    base = home.resolve().parent
    files = {}
    for name, rel in state.get("library", {}).items():
        path = (base / rel)
        if path.is_dir():
            for f in sorted(path.rglob("*")):
                if f.suffix in (".py", ".pyc") and "__pycache__" not in f.parts:
                    rel = f"{name}/{f.relative_to(path).as_posix()}"
                    files[rel] = f.read_bytes() if f.suffix == ".pyc" else f.read_text(encoding="utf-8")
        elif path.is_file() and path.suffix == ".pyc":
            files[f"{name}.pyc"] = path.read_bytes()
        elif path.is_file():
            files[f"{name}.py"] = path.read_text(encoding="utf-8")
        else:
            raise SystemExit(f"circadian: library {name} not found at {path}")
    return files


def helpers_module(cards: list[dict]) -> str:
    parts = [c["text"].strip() for c in cards if c["kind"] == "helper" and c["active"]]
    return ("\n\n\n".join(parts) + "\n") if parts else "# no helpers yet\n"


def run(main: str, files: dict[str, str | bytes], read_back: str | None = None) -> tuple[int, str, str, str | None]:
    """Run ``main`` in a fresh folder, isolated, with no environment variables (no secrets) and a time limit."""
    keep = ("PATH", "SYSTEMROOT", "SystemRoot", "TEMP", "TMP", "WINDIR")
    env = {k: v for k, v in os.environ.items() if k in keep}
    with tempfile.TemporaryDirectory(prefix="circadian_") as tmp:
        folder = Path(tmp)
        main = "import sys\nsys.path.insert(0, '.')\n" + main     # -I drops the script's folder from the path
        for name, text in {**files, "main.py": main}.items():
            target = folder / name
            target.parent.mkdir(parents=True, exist_ok=True)
            if isinstance(text, bytes):
                target.write_bytes(text)
            else:
                target.write_text(text, encoding="utf-8")
        try:
            proc = subprocess.run([sys.executable, "-I", "main.py"], cwd=folder, capture_output=True,
                                  text=True, timeout=TIMEOUT, env=env)
            code, out, err = proc.returncode, proc.stdout, proc.stderr
        except subprocess.TimeoutExpired:
            code, out, err = -1, "", f"timed out after {TIMEOUT}s"
        back = None
        if read_back and (folder / read_back).exists():
            back = (folder / read_back).read_text(encoding="utf-8")
        return code, out[-3000:], err[-3000:], back


NORMALIZE = '''
def normalize(v):
    if v is None or isinstance(v, (bool, int, str)):
        return v
    if isinstance(v, float):
        return round(v, 6)
    if isinstance(v, dict):
        return {str(k): normalize(x) for k, x in v.items()}
    if isinstance(v, (set, frozenset)):
        return sorted((normalize(x) for x in v), key=repr)
    if isinstance(v, (list, tuple)):
        return [normalize(x) for x in v]
    return repr(v)
'''

DREAM_RUNNER = "import copy, json, random, sys\nsys.path.insert(0, '.')\n" + NORMALIZE + '''
try:
    import dream
    rng = random.Random(SEED)
    cases, expected = [], []
    for _ in range(N):
        case = json.loads(json.dumps(dream.make_case(rng)))
        cases.append(case)
        expected.append(normalize(dream.reference(**copy.deepcopy(case))))
    out = {"prompt": str(dream.PROMPT), "cases": cases, "expected": expected}
except Exception as exc:
    out = {"error": f"{type(exc).__name__}: {exc}"}
json.dump(out, open("out.json", "w", encoding="utf-8"))
'''

SOLVE_RUNNER = "import json, sys\nsys.path.insert(0, '.')\n" + NORMALIZE + '''
cases = json.load(open("cases.json", encoding="utf-8"))
try:
    import solution
    solve = solution.solve
except Exception as exc:
    json.dump({"error": f"{type(exc).__name__}: {exc}"}, open("out.json", "w"))
    raise SystemExit(0)
res = []
for case in cases:
    try:
        res.append({"ok": True, "value": normalize(solve(**case))})
    except Exception as exc:
        res.append({"ok": False, "error": f"{type(exc).__name__}: {exc}"})
json.dump({"results": res}, open("out.json", "w", encoding="utf-8"))
'''


def same(a, b, tol: float = 1e-6) -> bool:
    if isinstance(a, bool) or isinstance(b, bool):
        return a == b
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return abs(a - b) <= tol * max(1.0, abs(b))
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(same(x, y) for x, y in zip(a, b))
    if isinstance(a, dict) and isinstance(b, dict):
        return a.keys() == b.keys() and all(same(a[k], b[k]) for k in a)
    return a == b


def imports(source: str) -> set[str]:
    found = set()
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Import):
            found |= {a.name.split(".")[0] for a in node.names}
        elif isinstance(node, ast.ImportFrom) and node.module:
            found.add(node.module.split(".")[0])
    return found


# ---------------------------------------------------------------- commands
def cmd_init(home: Path, args) -> None:
    if (home / "state.json").exists():
        print(f"A Circadian mind already exists at {home}.")
        return
    library = {}
    base = home.resolve().parent
    for item in args.library:
        name, sep, path = item.partition("=")
        target = Path(path).resolve()
        if not sep or not target.exists():
            raise SystemExit(f"circadian: --library expects NAME=PATH to an existing file or folder, got {item!r}")
        library[name] = os.path.relpath(target, base)
    home.mkdir(parents=True, exist_ok=True)
    save(home, "state.json", {"day": 0, "library": library, "created": time.strftime("%Y-%m-%d")})
    save(home, "cards.json", [])
    (home / "dreams").mkdir(exist_ok=True)
    print(f"Circadian mind ready at {home}" + (f" (libraries: {', '.join(library)})" if library else ""))


def cmd_recall(home: Path, args) -> None:
    task = text_or_file(args.task)
    cards = [c for c in load(home, "cards.json", []) if c["active"]]
    want = words(task)
    scored = []
    for c in cards:
        key = words(c["when"] + " " + c["theme"])
        if key and want:
            score = len(want & key) / min(len(key), len(want))
            if score >= 0.25:
                scored.append((score, c))
    scored.sort(key=lambda sc: -sc[0])
    chosen = [c for _, c in scored[:5]]
    recalls = load(home, "recalls.json", {})
    recalls.pop(task.strip(), None)
    recalls[task.strip()] = [c["id"] for c in chosen]
    save(home, "recalls.json", dict(list(recalls.items())[-200:]))
    if not chosen:
        print(f"Nothing learned applies to this task yet ({len(cards)} active cards).")
        return
    print("What you have learned that applies (each one checked by running code):")
    for c in chosen:
        if c["kind"] == "lesson":
            print(f"- [{c['id']}] {c['text']}")
        else:
            print(f"- [{c['id']}] helper in {home / 'skills.py'} (add {home} to sys.path, `import skills`):")
            for line in api_lines(c["text"]):
                print(f"    {line}")


def api_lines(source: str) -> list[str]:
    out = []
    for node in ast.parse(source).body:
        if isinstance(node, ast.FunctionDef) and not node.name.startswith("_"):
            doc = (ast.get_docstring(node) or "").splitlines()
            out.append(f"skills.{node.name}({', '.join(a.arg for a in node.args.args)})" + (f": {doc[0]}" if doc else ""))
    return out


def salience(passed: bool, attempts: int, task: str, earlier: list[dict]) -> tuple[float, list[str]]:
    score, why = 0.0, []
    if not passed:
        score, why = 1.0, ["failed"]
    elif attempts > 1:
        score, why = 0.5, ["struggled"]
    if attempts > 1:
        score += min(0.5, 0.15 * (attempts - 1))
    if score:
        me = words(task)
        again = sum(1 for e in earlier if e["salience"] > 0 and me and
                    len(me & words(e["task"])) / len(me) >= 0.5)
        if again:
            score += min(0.6, 0.2 * again)
            why.append(f"recurring x{again}")
    return round(score, 2), why


def cmd_record(home: Path, args) -> None:
    state = load(home, "state.json", {})
    task = text_or_file(args.task).strip()
    if not task:
        raise SystemExit("circadian: --task must say what was asked")
    passed = bool(args.passed)
    attempts = max(1, args.attempts)
    journal = lines(home, "journal.jsonl")
    score, why = salience(passed, attempts, task, [e for e in journal if e["day"] == state["day"]])
    if args.imagined:
        why.append("imagined")
    recalls = load(home, "recalls.json", {})
    used = recalls.pop(task, [])
    if used:
        save(home, "recalls.json", recalls)
        cards = load(home, "cards.json", [])
        for c in cards:
            if c["id"] in used:
                c["uses"] += 1
                c["helped"] += int(passed and attempts == 1)
        save(home, "cards.json", cards)
    row = {"day": state["day"], "time": time.strftime("%Y-%m-%dT%H:%M:%S"), "task": task,
           "tried": text_or_file(args.tried), "first_tried": text_or_file(args.first_tried),
           "passed": passed, "attempts": attempts, "first_try": passed and attempts == 1,
           "feedback": text_or_file(args.feedback), "imagined": bool(args.imagined),
           "cards_used": used, "salience": score, "reasons": why}
    append(home, "journal.jsonl", row)
    print(f"recorded (day {state['day']}, {'first try' if row['first_try'] else 'passed' if passed else 'failed'}"
          f", salience {score}{', ' + ', '.join(why) if why else ''})")


def cmd_today(home: Path, args) -> None:
    day = load(home, "state.json", {})["day"]
    today = [e for e in lines(home, "journal.jsonl") if e["day"] == day]
    gripping = sorted([e for e in today if e["salience"] > 0], key=lambda e: -e["salience"])
    print(f"Day {day}: {len(today)} experiences, {len(gripping)} gripping. Dream on these:\n")
    for i, e in enumerate(gripping, 1):
        print(f"{i}. [{e['salience']}: {', '.join(e['reasons'])}] {e['task']}")
        if e["first_tried"]:
            print(f"   first tried: {e['first_tried'][:400]}")
        print(f"   tried: {e['tried'][:400]}")
        if e["feedback"]:
            print(f"   feedback: {e['feedback'][:400]}")
    if not gripping:
        print("Nothing gripped the agent today. A quiet night is fine: run wake-up.")


def cmd_dream(home: Path, args) -> None:
    source = text_or_file(args.file)
    state = load(home, "state.json", {})
    forbidden = imports(source) & {n for n in state.get("library", {})}
    if forbidden:
        raise SystemExit(f"rejected: the reference must not use {', '.join(sorted(forbidden))}; "
                         "compute the truth in plain Python so the real library is checked against it")
    seed = random.randrange(10**6)
    main = DREAM_RUNNER.replace("SEED", str(seed)).replace("range(N)", f"range({CASES})")
    code, out, err, back = run(main, {"dream.py": source}, read_back="out.json")
    data = json.loads(back) if back else {"error": (err or out or "dream did not run").strip()[-500:]}
    if "error" in data:
        raise SystemExit(f"rejected: {data['error']}")
    if not data["cases"] or not all(isinstance(c, dict) and c for c in data["cases"]):
        raise SystemExit("rejected: make_case must return a non-empty dict of arguments")
    if len({json.dumps(x, sort_keys=True) for x in data["expected"]}) < 2:
        raise SystemExit("rejected: every case has the same answer; vary make_case")
    dreams = sorted((home / "dreams").glob("d*.json"))
    dream_id = f"d{len(dreams) + 1:04d}"
    save(home, f"dreams/{dream_id}.json", {"id": dream_id, "day": state["day"], "theme": args.theme,
                                           "imagined": bool(args.imagined), "prompt": data["prompt"],
                                           "cases": data["cases"], "expected": data["expected"],
                                           "source": source, "attempts": [], "trusted": False})
    print(f"{dream_id} ready: {data['prompt']}")
    print(f"signature: def solve({', '.join(data['cases'][0])}):")
    print(f"Solve it fresh with the real library, then: circadian.py solve {dream_id} <solution file>")


def cmd_solve(home: Path, args) -> None:
    path = home / "dreams" / f"{args.dream}.json"
    if not path.exists():
        raise SystemExit(f"circadian: no dream {args.dream}")
    dream = json.loads(path.read_text(encoding="utf-8"))
    code = text_or_file(args.file)
    files = {**library_files(home), "skills.py": helpers_module(load(home, "cards.json", [])),
             "solution.py": code, "cases.json": json.dumps(dream["cases"])}
    _, out, err, back = run(SOLVE_RUNNER, files, read_back="out.json")
    data = json.loads(back) if back else {"error": (err or out or "no output").strip()[-500:]}
    if "error" in data:
        right, detail = [False] * len(dream["cases"]), f"error: {data['error']}"
    else:
        right = [r["ok"] and same(r["value"], w) for r, w in zip(data["results"], dream["expected"])]
        detail = ""
        for i, (r, w) in enumerate(zip(data["results"], dream["expected"])):
            if not (r["ok"] and same(r["value"], w)):
                got = r["value"] if r["ok"] else f"error {r['error']}"
                detail = (f"case {i}: input {json.dumps(dream['cases'][i])[:300]}\n  expected {json.dumps(w)[:200]}"
                          f"\n  got      {json.dumps(got)[:200]}")
                break
    ok = all(right)
    dream["attempts"].append({"code": code, "passed": ok, "right": sum(right)})
    if ok and not dream["trusted"]:
        dream["trusted"], dream["solution"] = True, code
    save(home, f"dreams/{dream['id']}.json", dream)
    n = len(dream["attempts"])
    if ok:
        print(f"{dream['id']} PASSED on attempt {n}: all {len(right)} cases agree. Trusted.")
    else:
        print(f"{dream['id']} failed on attempt {n}: {sum(right)}/{len(right)} cases right.\n{detail}")


def protected(home: Path, cards: list[dict]) -> list[str]:
    """Everything already learned must still hold: every active probe, and every trusted dream's solution."""
    failures = []
    libs = library_files(home)
    skills = helpers_module(cards)
    for c in cards:
        if c["active"]:
            code, out, err, _ = run(c["probe"], {**libs, "skills.py": skills})
            if code != 0:
                failures.append(f"{c['id']} probe: {(err or out).strip().splitlines()[-1:] or ['failed']}")
    for path in sorted((home / "dreams").glob("d*.json")):
        d = json.loads(path.read_text(encoding="utf-8"))
        if not d.get("trusted"):
            continue
        files = {**libs, "skills.py": skills, "solution.py": d["solution"], "cases.json": json.dumps(d["cases"])}
        _, _, _, back = run(SOLVE_RUNNER, files, read_back="out.json")
        res = json.loads(back) if back else {}
        good = "results" in res and all(r["ok"] and same(r["value"], w) for r, w in zip(res["results"], d["expected"]))
        if not good:
            failures.append(f"{d['id']} (trusted dream) no longer passes")
    return failures


def cmd_admit(home: Path, args) -> None:
    state = load(home, "state.json", {})
    cards = load(home, "cards.json", [])
    dreams = [json.loads(p.read_text(encoding="utf-8")) for p in (home / "dreams").glob("d*.json")]
    theme = [d for d in dreams if d["theme"] == args.theme]
    trusted = [d for d in theme if d["trusted"]]
    hard = [d for d in trusted if not d["attempts"][0]["passed"]]
    if len(trusted) < MIN_TRUSTED:
        raise SystemExit(f"declined: theme {args.theme!r} has {len(trusted)} trusted dreams; "
                         f"dream and solve at least {MIN_TRUSTED} first")
    probe = text_or_file(args.probe)
    if not probe.strip():
        raise SystemExit("declined: a card needs a probe, code that asserts what it claims")
    text = text_or_file(args.text if args.kind == "lesson" else args.file).strip()
    if args.kind == "helper":
        tree = ast.parse(text)
        names = [n.name for n in tree.body if isinstance(n, ast.FunctionDef)]
        loose = [n for n in tree.body if not isinstance(n, (ast.FunctionDef, ast.Import, ast.ImportFrom, ast.Expr))]
        taken = {name for c in cards if c["kind"] == "helper" and c["active"] for name in
                 [n.name for n in ast.parse(c["text"]).body if isinstance(n, ast.FunctionDef)]}
        if not names or loose or set(names) & taken:
            raise SystemExit("declined: a helper is new functions only (imports allowed), with unused names")
    card = {"id": f"c{len(cards) + 1:03d}", "kind": args.kind, "theme": args.theme, "when": args.when,
            "text": text, "probe": probe, "night": state["day"], "active": True, "uses": 0, "helped": 0,
            "evidence": {"trusted_dreams": len(trusted), "failed_first": len(hard), "dreams": len(theme)},
            "history": []}
    code, out, err, _ = run(probe, {**library_files(home), "skills.py": helpers_module(cards + [card])})
    if code != 0:
        raise SystemExit(f"declined: the probe does not pass against the real code\n{(err or out).strip()[-800:]}")
    broken = protected(home, cards + [card])
    if broken:
        raise SystemExit("rolled back: it would break what was already learned\n- " + "\n- ".join(broken))
    cards.append(card)
    save(home, "cards.json", cards)
    (home / "skills.py").write_text(helpers_module(cards), encoding="utf-8")
    print(f"admitted {card['id']} ({args.kind}, theme {args.theme!r}): probe passes, nothing old broke; "
          f"evidence {len(trusted)} trusted dreams, {len(hard)} failed first")


def cmd_verify(home: Path, args) -> None:
    cards = load(home, "cards.json", [])
    libs = library_files(home)
    retired = 0
    for c in cards:
        if not c["active"]:
            continue
        code, out, err, _ = run(c["probe"], {**libs, "skills.py": helpers_module(cards)})
        if code != 0:
            c["active"] = False
            c["history"].append(f"{time.strftime('%Y-%m-%d')}: retired, probe no longer passes")
            retired += 1
            body = c["text"] if c["kind"] == "lesson" else "; ".join(api_lines(c["text"]))
            print(f"retired {c['id']}: {body[:160]}")
    save(home, "cards.json", cards)
    (home / "skills.py").write_text(helpers_module(cards), encoding="utf-8")
    print(f"verified {sum(c['active'] for c in cards)} active cards; retired {retired}")


def cmd_wake_up(home: Path, args) -> None:
    state = load(home, "state.json", {})
    day = state["day"]
    dreams = [json.loads(p.read_text(encoding="utf-8")) for p in (home / "dreams").glob("d*.json")]
    tonight = [d for d in dreams if d["day"] == day]
    cards = [c for c in load(home, "cards.json", []) if c["night"] == day]
    report = {"night": day, "time": time.strftime("%Y-%m-%dT%H:%M:%S"),
              "themes": sorted({d["theme"] for d in tonight}), "dreams": len(tonight),
              "trusted": sum(d["trusted"] for d in tonight),
              "failed_first": sum(bool(d["attempts"]) and not d["attempts"][0]["passed"] for d in tonight),
              "admitted": [c["id"] for c in cards], "summary": args.summary or ""}
    append(home, "nights.jsonl", report)
    state["day"] = day + 1
    save(home, "state.json", state)
    print(f"night {day} done: {report['dreams']} dreams, {report['trusted']} trusted, "
          f"{report['failed_first']} failed first, {len(cards)} admitted. Day {day + 1} begins.")


def cmd_stats(home: Path, args) -> None:
    journal = [e for e in lines(home, "journal.jsonl") if not e["imagined"]]
    days = sorted({e["day"] for e in journal})
    print("day  tasks  first-try  solved  with-cards first-try")
    for d in days:
        es = [e for e in journal if e["day"] == d]
        withc = [e for e in es if e["cards_used"]]
        wc = f"{sum(e['first_try'] for e in withc)}/{len(withc)}" if withc else "-"
        print(f"{d:>3}  {len(es):>5}  {sum(e['first_try'] for e in es) / len(es):>9.0%}  "
              f"{sum(e['passed'] for e in es) / len(es):>6.0%}  {wc:>10}")
    if not days:
        print("(no tasks recorded yet)")
    nights = lines(home, "nights.jsonl")
    if nights:
        print("\nnight  dreams  trusted  failed-first  admitted")
        for n in nights:
            print(f"{n['night']:>5}  {n['dreams']:>6}  {n['trusted']:>7}  {n['failed_first']:>12}  {len(n['admitted']):>8}")


def cmd_status(home: Path, args) -> None:
    state = load(home, "state.json", {})
    cards = load(home, "cards.json", [])
    print(f"Circadian at {home}: day {state['day']}, libraries {state.get('library') or 'none'}")
    print(f"{sum(c['active'] for c in cards)} active cards, {sum(not c['active'] for c in cards)} retired")
    for c in cards:
        mark = "" if c["active"] else " (retired)"
        body = c["text"] if c["kind"] == "lesson" else "; ".join(api_lines(c["text"]))
        print(f"- {c['id']} {c['kind']}{mark} [{c['theme']}] used {c['uses']}, helped {c['helped']}: {body[:200]}")
    print()
    cmd_stats(home, args)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="circadian")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("init")
    p.add_argument("--library", action="append", default=[], metavar="NAME=PATH")
    p = sub.add_parser("recall")
    p.add_argument("task")
    p = sub.add_parser("record")
    p.add_argument("--task", required=True)
    p.add_argument("--tried", default="")
    p.add_argument("--first-tried", default="")
    p.add_argument("--feedback", default="")
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--passed", action="store_true")
    g.add_argument("--failed", action="store_true")
    p.add_argument("--attempts", type=int, default=1)
    p.add_argument("--imagined", action="store_true")
    sub.add_parser("today")
    p = sub.add_parser("dream")
    p.add_argument("file")
    p.add_argument("--theme", required=True)
    p.add_argument("--imagined", action="store_true")
    p = sub.add_parser("solve")
    p.add_argument("dream")
    p.add_argument("file")
    p = sub.add_parser("admit")
    p.add_argument("kind", choices=["lesson", "helper"])
    p.add_argument("--theme", required=True)
    p.add_argument("--when", required=True, help="words describing tasks this applies to")
    p.add_argument("--text", help="the lesson (lesson cards)")
    p.add_argument("--file", help="the helper source file (helper cards)")
    p.add_argument("--probe", required=True, help="code that asserts what the card claims")
    sub.add_parser("verify")
    p = sub.add_parser("wake-up")
    p.add_argument("--summary", default="")
    sub.add_parser("status")
    sub.add_parser("stats")
    args = ap.parse_args(argv)

    home = find_home()
    if args.cmd == "init":
        cmd_init(home, args)
        return 0
    if not (home / "state.json").exists():
        print(f"No Circadian mind found (looked for {HOME_NAME}/ here and above). Run: circadian.py init",
              file=sys.stderr)
        return 2
    if args.cmd == "admit" and args.kind == "lesson" and not args.text:
        ap.error("admit lesson needs --text")
    if args.cmd == "admit" and args.kind == "helper" and not args.file:
        ap.error("admit helper needs --file")
    {"recall": cmd_recall, "record": cmd_record, "today": cmd_today, "dream": cmd_dream, "solve": cmd_solve,
     "admit": cmd_admit, "verify": cmd_verify, "wake-up": cmd_wake_up, "status": cmd_status,
     "stats": cmd_stats}[args.cmd](home, args)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
