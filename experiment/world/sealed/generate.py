"""Deterministically generate tasks, hidden cases, reference and naive solutions,
and compile the sourceless library into public/tally.pyc."""

import json
import py_compile
import random
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from domains import TRAIN, TEST
from templates import TEMPLATES, code

SEALED = Path(__file__).resolve().parent
WORLD = SEALED.parent
PUBLIC = WORLD / "public"
N_CASES = 6
FAMS = ["A", "B", "C", "D", "E", "F"]
TRAIN_DOMS = list(TRAIN)
TEST_DOMS = list(TEST)
COMBOS = ["X_AE", "X_BD", "X_CE", "X_FB", "X_DA", "X_EF"]


def render(args, spec):
    out = {}
    for name in spec:
        v = args[name]
        if isinstance(v, dict) and "$tally" in v:
            out[name] = f"tally.{v['$tally']}({v['data']!r})"
        else:
            out[name] = repr(v)
    return out


def tally_args(tpl, args):
    return [n for n in tpl.args if isinstance(args[n], dict) and "$tally" in args[n]]


def build_task(task_id, tpl_name, dom_name, D):
    tpl = TEMPLATES[tpl_name]
    rng = random.Random(f"tally-world/{task_id}/{tpl_name}/{dom_name}")
    for _ in range(200):
        cases = []
        for i in range(N_CASES):
            args = tpl.case(rng, D, i)
            cases.append({"args": args, "expected": tpl.oracle(args, D)})
        if len({json.dumps(c["expected"], sort_keys=True) for c in cases}) > 1:
            break
    else:
        raise RuntimeError(f"no answer variety for {task_id}")
    prompt = tpl.prompt(D)
    targs = tally_args(tpl, cases[0]["args"])
    prompt += (" The tally objects are: " + ", ".join(f"`{n}`" for n in targs) + "."
               if targs else "")
    public = {"id": task_id, "prompt": prompt, "signature": tpl.sig,
              "example": {"args": render(cases[0]["args"], tpl.args), "expected": cases[0]["expected"]}}
    sealed = {"template": tpl_name, "domain": dom_name, "families": tpl.fams, "cases": cases}
    return public, sealed, code(tpl.ref, D), code(tpl.naive, D)


def plan():
    splits = {}
    for day in range(4):
        items = []
        for f_i, fam in enumerate(FAMS):
            items.append((f"{fam}_tr1", TRAIN_DOMS[(day * 2 + f_i) % 6]))
            items.append((f"{fam}_tr2", TRAIN_DOMS[(day * 2 + f_i + 3) % 6]))
        random.Random(f"order/day{day}").shuffle(items)
        splits[f"day{day}"] = items
    items = []
    for f_i, fam in enumerate(FAMS):
        third = "te1" if f_i % 2 == 0 else "te2"
        for k, tname in enumerate(["te1", "te2", third]):
            items.append((f"{fam}_{tname}", TEST_DOMS[(f_i + k) % 3]))
    for c_i, combo in enumerate(COMBOS):
        items.append((combo, TEST_DOMS[c_i % 3]))
    random.Random("order/test").shuffle(items)
    splits["test"] = items
    return splits


def main():
    for sub in ("reference", "naive"):
        shutil.rmtree(SEALED / sub, ignore_errors=True)
        (SEALED / sub).mkdir()
    (PUBLIC / "tasks").mkdir(parents=True, exist_ok=True)
    all_sealed = {}
    for split, items in plan().items():
        pub_tasks = []
        for idx, (tpl_name, dom_name) in enumerate(items):
            task_id = f"{split}_{idx:02d}"
            D = TRAIN.get(dom_name) or TEST[dom_name]
            pub, sealed, ref, naive = build_task(task_id, tpl_name, dom_name, D)
            sealed["split"] = split
            pub_tasks.append(pub)
            all_sealed[task_id] = sealed
            (SEALED / "reference" / f"{task_id}.py").write_text(ref, encoding="utf-8")
            (SEALED / "naive" / f"{task_id}.py").write_text(naive, encoding="utf-8")
        (PUBLIC / "tasks" / f"{split}.json").write_text(
            json.dumps(pub_tasks, indent=1, ensure_ascii=False), encoding="utf-8")
    (SEALED / "cases.json").write_text(json.dumps(all_sealed, indent=1, ensure_ascii=False), encoding="utf-8")
    py_compile.compile(str(SEALED / "tally.py"), cfile=str(PUBLIC / "tally.pyc"),
                      dfile="tally.py", doraise=True)
    print(f"generated {len(all_sealed)} tasks")


if __name__ == "__main__":
    main()
