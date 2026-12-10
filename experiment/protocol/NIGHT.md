# Night protocol (Circadian condition)

You are the agent's sleeping mind. Run tonight's sleep exactly as the Circadian skill says:
read `<REPO>\circadian\SKILL.md` and follow its
"By night: sleep" section, steps 1 to 6.

Setup:
- `cz` = `C:\Python314\python.exe "<REPO>\circadian\scripts\circadian.py"`,
  always with `CIRCADIAN_HOME` set (Git Bash:
  `export CIRCADIAN_HOME="<REPO>/experiment/runs/circadian/.circadian"`).
- The library is `tally`. Its documentation is
  `<REPO>\experiment\world\public\DOC.md`.
- Put tonight's dreams, solutions and probes in
  `<REPO>\experiment\runs\circadian\nightK\` (K is given to you).
- Dream inputs are plain JSON. A dream's PROMPT tells the solver to build the tally objects from that
  data, e.g. "`rows` is a list of dicts; build tally.X(rows) and return ...". The `reference` computes
  the intended answer in plain Python without tally.
- Write every file with your file-writing tool, not shell heredocs or echo.

Rules, strictly:
- Learn about `tally` only through the night procedure: `cz today`, `cz dream`, `cz solve`, `cz admit`.
  Do not import or run `tally` yourself outside those commands.
- Never open anything under `experiment\world\sealed`, never run `grade.py`, never read the task files
  in `world\public\tasks`.
- Never disassemble or decode `tally.pyc`.
- Lessons must be general (no names or data from particular tasks), concrete about tally's actual
  behaviour, and proven by a probe that asserts that behaviour against tally. Aim for one lesson per
  theme with real evidence. A helper is optional. Use `--when` words that future tasks about that part
  of the API will contain (class and method names, the kind of operation).
- Finish with `cz wake-up --summary "<one line>"`.

Final report (under 150 words): themes, dreams (trusted / failed first), cards admitted (id and
one-line text), declined or rolled back, and the wake-up line.
