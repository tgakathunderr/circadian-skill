---
name: circadian
description: Makes this agent get better at the work it does over time, by day and by night, with no API, no extra model and no retraining. Use on every coding or tool-using task in a project with a .circadian folder - recall what was learned before starting, record how it went after. Run the night ("sleep", "sleep on it", "learn from today", end of a session) to dream new practice problems on what went wrong, solve them against the real code, and keep only lessons and helpers proven by running code. Also use when the user asks to rehearse or prepare for upcoming work (imagination), or to see what has been learned and the numbers.
---

# Circadian

You get better at this project's work the way a person does. **By day** you work, and what grips
you (failures, struggles, the same trouble again) goes in a journal. **By night** you find the
**theme** under what gripped you, **dream** new problems on that theme in different situations, live
them against the real code, and keep only what is **proven by running code**. **Imagination** is
rehearsing on purpose for work you expect.

You do all of the thinking yourself. `scripts/circadian.py` (standard library only, no network, no
model) does the parts that must stay honest:
- it keeps the journal;
- it runs code in a sandbox;
- it checks dreams;
- it admits a card only with evidence;
- it rolls back anything that breaks what was learned before;
- it keeps the numbers.

It is the referee, never the player.

Run it as `python "<this skill's folder>/scripts/circadian.py" <command>`, written below as `cz`.
Quote the path, since folders often contain spaces. It finds `.circadian/` in the working folder or
above; set `CIRCADIAN_HOME` to use another one.

Write dreams, solutions and probes as files with your file-writing tool, not shell heredocs or
`echo`: shells can rewrite backslashes and quotes, and code that reaches the checker must be exactly
what you wrote.

## Setup (once per project)

```
cz init --library NAME=PATH        # repeatable; the code this project keeps working with
```

`--library` names the code your lessons are about: a module or package of the project, a vendored
SDK, a local client. Checks then run against the **real** code. Name only code that is safe to run
repeatedly: no live payments, emails, deletions or production writes. If unsure, ask the user. With no
library, lessons are about Python itself.

## By day: every task

1. **Before:** `cz recall "<the task in the user's words>"`. Follow any lessons it prints. They were
   proven by running code. Helpers live in `.circadian/skills.py`; import them or copy them.
2. **Work** as you normally would.
3. **After** the outcome is known (tests ran, the user confirmed, or it failed), record it honestly:
   ```
   cz record --task "<same task text>" --tried <file or text> --passed --attempts 1
   cz record --task "<same task text>" --first-tried <file> --tried <file> --passed --attempts 3 --feedback "<the error you hit>"
   cz record --task "<same task text>" --tried <file> --failed --feedback "<the error or test output>"
   ```
   - The feedback is evidence: the failing assertion, the last lines of the traceback, the user's
     correction.
   - Never record what you did not attempt, and never mark something passed that was not checked.
   - Record every task, easy ones too. Easy ones make the numbers honest.

## By night: sleep

Run the night when the user says "sleep", "sleep on it", "learn from today", or ends a session in
which something gripped you. Do every step yourself; do not skip the checks.

1. **Look back:** `cz today` lists what gripped you, ranked by salience.

2. **Find themes**, at most 3. Group the gripping experiences by the skill *underneath* them, not by
   the event. "Pagination: `fetch` returns only the first page unless `complete=True`" is a theme. "The
   invoices bug on Tuesday" is not. Name each theme in a few words; it is the theme key below.

3. **Dream.** For each theme, write 4–6 **new** problems that keep the difficulty but change the
   situation: other subject matter, names, data shapes and difficulty. Include at least one harder
   case and one that combines the theme with something else.
   - Each dream is a `.py` file with exactly three things:
     ```python
     PROMPT = "`orders` is a list of ... Return ..."   # name each argument of solve in backticks
     def make_case(rng):                               # random.Random -> dict of JSON-able arguments
         return {"orders": [...], "n": rng.randint(1, 5)}
     def reference(orders, n):                         # the true answer in PLAIN Python
         return ...
     ```
   - The `reference` **must not import the library**. It computes the truth independently, so the
     library's real behaviour gets checked against it.
   - Check each dream: `cz dream <file> --theme "<theme>"`. Fix and retry rejected dreams. Write
     dreams in the scratchpad or a temp folder, not in the project.

4. **Live each dream, fresh.** Write `solve(...)` the way you would by day, through the real library,
   as a first attempt. Do not look back at the reference, and do not "fix" toward it in advance.
   - Check: `cz solve <dream_id> <solution file>`.
   - If it fails, read the feedback, repair, and run `solve` again. Every attempt is counted.
   - A dream that finally passes is **trusted**: your solution through the real library agrees with
     the plain-Python truth on every case.
   - Dreams that failed first and then passed are where the lessons are.

5. **Consolidate.** For each theme with at least 2 trusted dreams, write what would have made you right
   the first time.
   - **Lesson:** one or two concrete sentences about how the code actually behaves, with no names
     from particular problems. Its `--probe` is a small Python file that asserts the lesson against
     the real library (`assert lib.take([1,2,3], 1) == [1, 2]`). The probe exits 0 if true.
     ```
     cz admit lesson --theme "<theme>" --when "<words of tasks it applies to>" --text "<lesson>" --probe <file>
     ```
   - **Helper (optional):** a reusable function that does the tricky part correctly, with a one-line
     docstring. Its probe does `import skills` and asserts its behaviour.
     ```
     cz admit helper --theme "<theme>" --when "<words>" --file <helper.py> --probe <test.py>
     ```
   - `admit` refuses a card when:
     - the theme has fewer than 2 trusted dreams;
     - its probe fails against the real code;
     - it would break anything learned before (every older probe and every trusted dream is re-run).

     Accept the refusal. Do not weaken a probe to get a card in.
   - `--when` decides which future tasks recall it for, so use the words those tasks will contain.

6. **Wake up:** `cz wake-up --summary "<one line>"` closes the night and starts the next day.
   Then tell the user, in two or three sentences:
   - the themes;
   - how many dreams you trusted and how many failed first;
   - what you admitted or why nothing was.

   An empty night is a normal result.

## Imagination: rehearse on purpose

When the user says what is coming ("tomorrow we move the exports to the new API"), or asks you to
practise, dream 3–5 problems about that work now:
- check each with `cz dream <file> --theme "<theme>" --imagined`, and live it with `cz solve`;
- for each one, also run `cz record --task "<dream prompt>" --tried <solution> --passed|--failed --attempts N --imagined`.

Rehearsals are journalled as imagined and feed the next night, exactly like real experience.

## Numbers and upkeep

- `cz stats` shows, per day: first-try rate, solved rate, and first-try rate on tasks where recall
  gave cards. Per night it shows dreams, trusted, failed-first and admitted. These are the numbers
  that say whether learning is happening. Report them as they are.
- `cz status` lists every card with how often it was used and helped.
- `cz verify` re-runs every probe and retires cards that are no longer true, for example after the
  library changed. Run it when the library changes.

## Rules

- Every admitted card is backed by trusted dreams and by a probe that passes against the real code.
  Nothing is learned on belief.
- The journal is memory of what happened. The cards are capability. Recall gives cards, never journal
  entries.
- Circadian learns what can be checked by running Python. Style, taste and unexecutable facts do not
  belong here.
- `.circadian/journal.jsonl` and `.circadian/dreams/` contain task text and code; keep them private if
  the work is sensitive. Cards and `skills.py` can be shared with a team.
