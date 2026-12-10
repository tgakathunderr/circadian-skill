# Experiment: reproducing the results in PAPER.md

## Layout

```
world/public/        what agents may see: DOC.md, tally.pyc (no source), grade.py, tasks/day0-3.json, tasks/test.json
world/sealed/        the world builder's private half: source, generator, hidden cases, reference solutions
                     (the author of Circadian never read this folder during the experiment)
protocol/            the exact instructions given to each fresh agent: DAY.md, NIGHT.md, TEST.md
runs/circadian/      the learning run: .circadian/ (journal, cards, dreams, nights), dayK/ attempts, nightK/ dream files
runs/notes/          notes.md written from the clean journal
runs/control/        frozen agents on the day tasks (control for the day curve)
runs/test/           held-out test solutions per condition and repeat; circadian_home_rK = isolated store copies
runs/test/invalid_shared_store/   excluded runs (shared store, concurrency bug; see PAPER §5)
runs/poison/         poisoned journal, the night that learned from it, its notes, and their test runs
make_poison.py       builds the poisoned journal (the false hunches are fixed in this file)
verify_day.sh        independently re-grades a day's first and final attempts
results_test.json    per-task pass/fail for every test run
```

## Scoring

From `world/public/`:

```bash
python grade.py score test ../../runs/test/circadian_r1        # prints per-task results, then "summary: test N/24 passed"
python grade.py score day1 <dir-of-solutions>
python grade.py check day1_03 <solution.py>                    # day tasks only; test ids are refused
```

The `.pyc` was compiled for CPython 3.14. Run the grader and the referee with that version.

## Re-running

Each role is a fresh agent given one protocol file, with `K`, the folder and (for tests) the condition filled in. The order was:
1. Day 0 → Night 0 → Day 1 → Night 1 → Day 2 → Night 2 → Day 3 → Night 3. All with `CIRCADIAN_HOME=runs/circadian/.circadian`.
2. Notes: a fresh agent reads `runs/circadian/.circadian/journal.jsonl` and `DOC.md` and writes `runs/notes/notes.md`. It runs no code.
3. Copy the learned store to one isolated home per test repeat (without the journal). Then run TEST.md 3× per condition.
4. Poisoned:
   1. `python make_poison.py runs/circadian/.circadian/journal.jsonl runs/poison/circadian/.circadian/journal.jsonl` into a fresh `init`.
   2. One night on it.
   3. Notes from the same file.
   4. 3 test repeats each.

All agents in the reported runs were Claude Sonnet subagents.

Note: after the runs, the absolute repository path in `protocol/*.md` was replaced by `<REPO>` for publication; nothing else in the protocols changed.
