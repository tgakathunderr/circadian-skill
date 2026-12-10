# Day protocol (Circadian condition)

You are a programmer working through today's tasks with an unfamiliar library, `tally`.

Paths (absolute):
- `W` = `<REPO>\experiment\world\public`
- `R` = `<REPO>\experiment\runs\circadian`
- Python: `C:\Python314\python.exe`
- `cz` = `C:\Python314\python.exe "<REPO>\circadian\scripts\circadian.py"`,
  always run with the environment variable `CIRCADIAN_HOME=R\.circadian` (in Git Bash:
  `export CIRCADIAN_HOME="<REPO>/experiment/runs/circadian/.circadian"`).

Read `W\DOC.md` once. Today's tasks are in `W\tasks\dayK.json` (K is given to you), in order.

For each task:
1. `cz recall "<the task's prompt>"`. Follow any lessons it prints; they were proven by running code.
   If it lists helpers, they are in `R\.circadian\skills.py`. The grader runs your file alone, so
   copy any helper you use into your solution file.
2. Write your solution to `R\dayK\<id>.a1.py`, using DOC.md and the recalled lessons only. Do not
   import or run `tally` before this first check.
3. Check it from inside `W`: `C:\Python314\python.exe grade.py check <id> "R\dayK\<id>.a1.py"`.
4. If it fails, repair it from the feedback. From now on you may experiment with `tally` in Python
   (normal use, `dir`, `help`). Save each attempt as `<id>.a2.py`, `<id>.a3.py`. At most 3 attempts.
5. Copy the last attempt to `R\dayK\<id>.py`, then record honestly:
   `cz record --task "<prompt>" --first-tried "R\dayK\<id>.a1.py" --tried "R\dayK\<id>.py" (--passed|--failed) --attempts N --feedback "<one line: what the first failed check showed>"`
   - Omit `--feedback` and `--first-tried` if attempt 1 passed.
   - "passed" means the grader's check passed, including hidden cases.

Write every code file with your file-writing tool, not shell heredocs or echo.

Rules, strictly:
- Never open anything under `experiment\world\sealed`.
- Never disassemble or decode `tally.pyc` (no `dis`, `marshal`, bytecode reading, `inspect.getsource`).
- Do not read other days' folders or any file under `R\.circadian` except via `cz`.

Final report: a table with one row per task (id, first try pass/fail, final pass/fail, attempts), then
"first try: X/12, solved: Y/12". Nothing else.
