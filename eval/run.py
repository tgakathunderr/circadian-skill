"""Run one agent through days and nights, then test it on unseen tasks. One JSON line per event.

    python -m eval.run --agent circadian --model ollama:qwen2.5-coder:3b --days 6 --seeds 0 1 2

Protocols:
  ``learning``   N days on all families; then held-out (new domains) and combo (new compositions)
                 tests with episodic memory off (and, for reflexion, also on).
  ``forgetting`` days on families A, then days on families B; held-out A is tested after each phase.
"""

from __future__ import annotations

import argparse
import json
import time
from dataclasses import asdict
from pathlib import Path

from circadian.llm import make_llm
from circadian.llm.base import load_env_file
from circadian.sleep.night import SleepConfig
from circadian.wake.agent import AgentConfig
from circadian.worlds.quirklib import QuirkLib

from .baselines import KINDS, build

FAMILIES_A = ["rows", "fetch", "measure"]
FAMILIES_B = ["counter", "missing", "dates"]


def main(argv=None) -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--agent", choices=KINDS, required=True)
    ap.add_argument("--model", required=True, help="e.g. ollama:qwen2.5-coder:3b")
    ap.add_argument("--dreamer", default=None, help="optional separate model for dreaming")
    ap.add_argument("--protocol", choices=["learning", "forgetting"], default="learning")
    ap.add_argument("--days", type=int, default=6)
    ap.add_argument("--tasks-per-day", type=int, default=12)
    ap.add_argument("--test-tasks", type=int, default=24)
    ap.add_argument("--seeds", type=int, nargs="+", default=[0])
    ap.add_argument("--candidates", type=int, default=3)
    ap.add_argument("--rounds", type=int, default=2)
    ap.add_argument("--themes", type=int, default=3)
    ap.add_argument("--dreams", type=int, default=8)
    ap.add_argument("--imagination", type=int, default=2)
    ap.add_argument("--out", default=None)
    args = ap.parse_args(argv)

    load_env_file()
    llm = make_llm(args.model)
    dreamer = make_llm(args.dreamer) if args.dreamer else None
    world = QuirkLib()
    agent_cfg = AgentConfig(candidates=args.candidates, rounds=args.rounds)
    sleep_cfg = SleepConfig(max_themes=args.themes, dreams_per_theme=args.dreams)
    out = Path(args.out or f"reports/{args.protocol}_{args.agent}.jsonl")
    out.parent.mkdir(parents=True, exist_ok=True)

    def write(row: dict) -> None:
        row = {"agent": args.agent, "model": args.model, "dreamer": args.dreamer, "protocol": args.protocol,
               "time": time.strftime("%Y-%m-%dT%H:%M:%S"), **row}
        with out.open("a", encoding="utf-8") as f:
            f.write(json.dumps(row) + "\n")
        print(json.dumps({k: v for k, v in row.items() if k not in ("admitted", "declined", "themes")})[:400],
              flush=True)

    for seed in args.seeds:
        phases = [(None, args.days)] if args.protocol == "learning" else [(FAMILIES_A, args.days),
                                                                         (FAMILIES_B, args.days)]
        life = build(args.agent, llm, world, seed, agent_cfg, sleep_cfg, args.imagination, dreamer)
        day = 0
        for p, (families, days) in enumerate(phases):
            life.families = families
            for _ in range(days):
                start = time.time()
                d = life.wake(day, args.tasks_per_day)
                n = life.sleep_night(day)
                write({"seed": seed, "event": "day", "phase": p, **asdict(d), "night": asdict(n),
                       "store": life.store.summary(), "seconds": round(time.time() - start, 1)})
                day += 1
            if args.protocol == "forgetting":
                res = life.evaluate("heldout", args.test_tasks, seed=1000 + seed, families=FAMILIES_A)
                write({"seed": seed, "event": "test", "phase": p, "families": "A", **res})
        if args.protocol == "learning":
            for split in ("heldout", "combo"):
                n_tasks = args.test_tasks if split == "heldout" else max(8, args.test_tasks // 3)
                res = life.evaluate(split, n_tasks, seed=1000 + seed)
                write({"seed": seed, "event": "test", **res, "store": life.store.summary()})
                if args.agent == "reflexion":
                    res = life.evaluate(split, n_tasks, seed=1000 + seed, memory_on=True)
                    write({"seed": seed, "event": "test", **res})
        run_dir = out.parent / "runs" / f"{args.protocol}_{args.agent}_s{seed}"
        life.store.save(run_dir / "store")
        life.journal.save(run_dir / "journal.jsonl")


if __name__ == "__main__":
    main()
