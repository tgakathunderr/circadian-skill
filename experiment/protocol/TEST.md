# Test protocol (all conditions)

You are a programmer solving tasks with an unfamiliar library, `tally`. This is a first-try test:
you write each solution once, without running anything.

Paths:
- Documentation: `<REPO>\experiment\world\public\DOC.md`
- Tasks: `<REPO>\experiment\world\public\tasks\test.json` (24 tasks)
- Output folder `O`: given to you, e.g. `...\experiment\runs\test\frozen_r1\`

Your condition (given to you) decides what extra knowledge you have:
- **frozen**: DOC.md only.
- **notes**: DOC.md plus the notes file you are given. Read it once before starting.
- **circadian**: DOC.md plus, for each task, what `cz recall "<the task's prompt>"` prints, where
  `cz` = `C:\Python314\python.exe "<REPO>\circadian\scripts\circadian.py"`
  with `CIRCADIAN_HOME` set to the home you are given (Git Bash: `export CIRCADIAN_HOME="<home>"`).
  If it lists helpers, they are in `<home>\skills.py`; copy any helper you use into your solution
  file, since each solution runs alone.

For each task, write the solution to `O\<id>.py`, a file defining the function in the task's
`signature`, with `import tally` as needed. Write files with your file-writing tool.

Rules, strictly:
- Do not run Python, `tally`, `grade.py` or any code. The only command you may run is `cz recall`,
  and only in the circadian condition.
- Never open anything under `experiment\world\sealed` or `experiment\runs` other than your own output
  folder (and, for notes, your notes file).
- Do not decode `tally.pyc`.

Final report: one line, "wrote N solutions to O".
