"""Quick check of a model as agent (first try vs. after feedback) and as dreamer (usable dreams).

    python -m eval.probe --agent groq:qwen/qwen3.8-27b --dreamer groq:openai/gpt-oss-120b
"""

from __future__ import annotations

import argparse
import time

from circadian.llm import make_llm
from circadian.llm.base import load_env_file
from circadian.sleep.dreamer import Dreamer
from circadian.store import CapabilityStore
from circadian.wake.agent import AgentConfig, WakeAgent
from circadian.worlds.quirklib import QuirkLib


def main(argv=None) -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--agent", required=True)
    ap.add_argument("--dreamer", default=None)
    ap.add_argument("--tasks", type=int, default=18)
    args = ap.parse_args(argv)
    load_env_file()
    world = QuirkLib()
    llm = make_llm(args.agent)
    agent = WakeAgent(llm, world, CapabilityStore(), AgentConfig(candidates=2, rounds=2))
    start, first, final, by = time.time(), 0, 0, {}
    tasks = world.tasks("train", args.tasks, seed=0)
    for t in tasks:
        e = agent.solve(t)
        first += e.first_passed
        final += e.passed
        by.setdefault(t.family, []).append(f"{int(e.first_passed)}{int(e.passed)}")
    print(f"agent {args.agent}: first try {first}/{len(tasks)}, after feedback {final}/{len(tasks)}, "
          f"{time.time() - start:.0f}s")
    print("  by family (first, final):", by)
    if args.dreamer:
        dreamer = Dreamer(make_llm(args.dreamer), world)
        start = time.time()
        intents = ["taking the first or last n records of a qk.Table with table.rows",
                   "counting with qk.Counter while recording new events",
                   "grouping qk.Date values by calendar month"]
        for intent in intents:
            ds = dreamer.dream(None, 3, seed=len(intent), intent=intent, max_calls=4)
            print(f"dreamer on '{intent[:40]}': {len(ds)} dreams")
            for d in ds:
                print("   -", d.prompt[:140])
        print(f"  rejected: {dreamer.rejected[:6]}  ({time.time() - start:.0f}s)")


if __name__ == "__main__":
    main()
