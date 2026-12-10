"""Validate the sealed world: reference 100%, naive bite rates, answer variety,
grader check/refuse/score, sourceless import, and public wording."""

import json
import re
import shutil
import subprocess
import sys
import tempfile
from collections import defaultdict
from pathlib import Path

SEALED = Path(__file__).resolve().parent
PUBLIC = SEALED.parent / "public"
PY = sys.executable
SPLITS = ["day0", "day1", "day2", "day3", "test"]
BANNED = re.compile(r"quirk|trap|gotcha|pitfall|caveat|beware|surpris|counter.?intuitive|tricky|careful|watch out",
                    re.I)


def score(split, sol_dir):
    out = subprocess.run([PY, "-I", str(PUBLIC / "grade.py"), "score", split, str(sol_dir)],
                         capture_output=True, text=True, check=True).stdout
    return json.loads(out[:out.rindex("summary:")]), out.strip().splitlines()[-1]


def main():
    cases = json.loads((SEALED / "cases.json").read_text(encoding="utf-8"))
    problems = []
    ref, naive = {}, {}
    for split in SPLITS:
        r, _ = score(split, SEALED / "reference")
        n, _ = score(split, SEALED / "naive")
        ref.update(r)
        naive.update(n)
    counts = {s: len(json.loads((PUBLIC / "tasks" / f"{s}.json").read_text(encoding="utf-8"))) for s in SPLITS}
    print("task counts:", counts)
    print(f"reference pass: {sum(ref.values())}/{len(ref)}")
    if not all(ref.values()):
        problems.append(f"reference failures: {[k for k, v in ref.items() if not v]}")
    print(f"naive pass: {sum(naive.values())}/{len(naive)} = {sum(naive.values()) / len(naive):.3f}")
    fam = defaultdict(list)
    for tid, meta in cases.items():
        if len(meta["families"]) == 1:
            fam[meta["families"][0]].append(naive[tid])
        else:
            fam["combo"].append(naive[tid])
    for f, v in sorted(fam.items()):
        print(f"  naive {f}: {sum(v)}/{len(v)}")
        if f != "combo" and sum(v) / len(v) > 0.2:
            problems.append(f"family {f} naive rate too high")
    if sum(naive.values()) / len(naive) > 0.2:
        problems.append("naive overall too high")
    for tid, meta in cases.items():
        if len({json.dumps(c["expected"], sort_keys=True) for c in meta["cases"]}) < 2:
            problems.append(f"{tid}: all answers equal")
        if len(meta["cases"]) != 6:
            problems.append(f"{tid}: case count")
    # train/test template and domain separation
    tr = {(m["template"]) for m in cases.values() if m["split"] != "test"}
    te = {(m["template"]) for m in cases.values() if m["split"] == "test"}
    trd = {m["domain"] for m in cases.values() if m["split"] != "test"}
    ted = {m["domain"] for m in cases.values() if m["split"] == "test"}
    if tr & te or trd & ted:
        problems.append("train/test overlap")
    # check / refuse
    train_id = next(t for t, m in cases.items() if m["split"] == "day0")
    chk = subprocess.run([PY, "-I", str(PUBLIC / "grade.py"), "check", train_id,
                          str(SEALED / "reference" / f"{train_id}.py")], capture_output=True, text=True)
    print(f"check {train_id} (reference): rc={chk.returncode} last='{chk.stdout.strip().splitlines()[-1]}'")
    if chk.returncode != 0:
        problems.append("check failed on reference")
    chk2 = subprocess.run([PY, "-I", str(PUBLIC / "grade.py"), "check", train_id,
                           str(SEALED / "naive" / f"{train_id}.py")], capture_output=True, text=True)
    print(f"check {train_id} (naive): rc={chk2.returncode}")
    test_id = next(t for t, m in cases.items() if m["split"] == "test")
    ref_out = subprocess.run([PY, "-I", str(PUBLIC / "grade.py"), "check", test_id,
                              str(SEALED / "reference" / f"{test_id}.py")], capture_output=True, text=True)
    print(f"check {test_id}: '{ref_out.stdout.strip()}'")
    if ref_out.stdout.strip() != "test tasks cannot be checked":
        problems.append("test refusal missing")
    # sourceless import
    with tempfile.TemporaryDirectory() as tmp:
        shutil.copy(PUBLIC / "tally.pyc", Path(tmp) / "tally.pyc")
        imp = subprocess.run([PY, "-I", "-c", "import sys; sys.path.insert(0, sys.argv[1]); import tally;"
                              " print(tally.__file__, sorted(tally.__all__))", tmp], capture_output=True, text=True)
        print("sourceless import:", imp.returncode, imp.stdout.strip() or imp.stderr.strip())
        if imp.returncode != 0:
            problems.append("sourceless import failed")
    # wording
    for p in list(PUBLIC.rglob("*.md")) + list(PUBLIC.rglob("*.json")) + list(PUBLIC.rglob("*.py")):
        if BANNED.search(p.read_text(encoding="utf-8")):
            problems.append(f"banned word in {p.name}")
    print("public files:", sorted(str(p.relative_to(PUBLIC)) for p in PUBLIC.rglob("*") if p.is_file()))
    print("PROBLEMS:" if problems else "ALL CHECKS PASSED", *problems, sep="\n  ")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
