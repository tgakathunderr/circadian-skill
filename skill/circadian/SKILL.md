---
name: circadian
description: Continual learning of real capabilities for this agent, with no change to the model. Use it on every coding or tool-using task in a project that has a .circadian folder (or when the user asks the agent to learn from experience, remember how something works, or "sleep on it"): recall what has been learned before starting, record how the task went after finishing, and run sleep at the end of a session so the agent dreams new practice problems on what it struggled with and keeps only the lessons and helpers that are verified to help.
---

# Circadian: learn by day, dream by night

Circadian gives you a day/night cycle. By day you work and it journals what gripped you: failures,
struggles and surprises. At night it finds the **themes** in that material, **dreams new practice
problems** on each theme in different situations, solves them in a sandbox, checks every answer, and
keeps a lesson or a helper function **only if it measurably raises first-try success** on dreams it
was not written from. What it keeps lives in `.circadian/`, outside the model. Nothing about you is
retrained, and the journal (episodic memory) is never what makes you better.

All commands below are the `circadian` CLI (`pip install -e <path to the Circadian repo>`, or
`python -m circadian.cli`). It finds the nearest `.circadian/` folder by itself.

## Setup (once per project)

If the project has no `.circadian/` folder and the user wants learning, create one:

```bash
circadian init --model groq:openai/gpt-oss-20b --library mylib=src/mylib --doc docs/mylib.md
```

- `--model`: the model that rehearses dreams at night. Any spec works: `groq:<model>`,
  `anthropic:<model>`, `ollama:<model>`, `openai:<model>@<base_url>`. API keys come from the
  environment or a `.env` file; never write a key into a command or a file you commit.
- `--library NAME=PATH` (repeatable): code the agent keeps working with (an SDK, an internal client,
  a module of this repo). Dreams run against the **real** code, so lessons reflect how it actually
  behaves, not how it is documented. Omit it for general Python skills.
- `--doc`: optional documentation of that library, shown when solving dreams.
- Dreams execute model-written code against `--library`. Only name code that is safe to call
  repeatedly: no live payments, emails, deletions or production writes. If unsure, ask the user.

Ask the user before choosing a paid model; sleep makes many calls.

## Every task

1. **Before you start**, recall:
   ```bash
   circadian recall "<the task, in the user's words>"
   ```
   If it prints lessons, follow them; they were verified. If it lists helpers, you may
   `import skills` after adding `.circadian` to `sys.path`, or copy the helper into your code.
   If it prints "nothing learned applies", carry on normally.

2. **Do the task** as you would anyway.

3. **After you finish** (tests ran, the user confirmed, or it clearly failed), record it honestly:
   ```bash
   circadian record --task "<same task text>" --tried @path/to/final_code.py --passed --attempts 1
   circadian record --task "<same task text>" --tried @attempt.py --failed --feedback "<the error or test output>"
   ```
   - `--attempts N` when it took N tries; `--first-tried @file` if your first attempt differed.
   - `--feedback` is the concrete evidence: the failing assertion, the traceback's last lines, what the
     user said was wrong. Concrete feedback makes better themes.
   - Record failures and struggles especially; they are what the night learns from. Never record a
     task you did not attempt, and never mark something passed that was not checked.

## End of a session or day

```bash
circadian sleep
```

It prints the themes it found, how many dreams were checked, and each lesson or helper it learned
(with the measured before/after), declined or rolled back. Tell the user the outcome in a sentence or
two. Run it when the user ends the session, asks you to sleep or learn, or after a long run of work;
not after every task.

Optional, before expected work ("tomorrow we migrate the billing exports"):

```bash
circadian imagine "migrating billing exports to the new invoice API"
```

This rehearses problems like the expected work now; they feed the next night.

## Checking what has been learned

```bash
circadian status
```

Shows every lesson and helper, whether it is active, and how often it was used and helped.

## What Circadian can and cannot learn

- It learns what can be **checked by running Python**: library behaviour, data handling, API usage
  patterns, algorithms and edge cases. A dream counts only when two independent routes agree: the
  dreamer's plain-Python reference and a solution that goes through the real library.
- It does not learn taste, style or facts that cannot be executed. Those belong in ordinary notes.
- A lesson is admitted only with a measured gain and retired if it makes older skills worse, so the
  store stays small. An empty night is a normal outcome, not an error.

See `reference.md` in this folder for the Python API, for agents that are programs rather than chat
assistants.
