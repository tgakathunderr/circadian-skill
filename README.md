# Circadian

**A skill that makes your agent better at its work over time: learning by day, verifying by night. It needs no API, no extra model and no retraining.**

Your agent works as usual and journals what went wrong. At night it:
1. dreams new practice problems on those themes;
2. solves them against your real code;
3. keeps only the lessons and helpers that running code proves.

Wrong guesses never become memory.

| Held-out tasks, solved blind on the first try (Claude Sonnet, 3 repeats × 24 tasks) | Solved |
|---|---|
| Frozen agent, docs only | 49/72 (68%) |
| **Agent + Circadian** | **72/72 (100%)** |
| Agent + unverified notes, learned from experience with wrong diagnoses | 18/72 (25%) |
| **Agent + Circadian, learned from the same wrong experience** | **72/72 (100%)** |

All numbers come from a sealed library, with no source and six undocumented behaviours, built by a separate agent. See [PAPER.md](PAPER.md) for the method, all results, and the limitations. One limitation up front: on clean experience, plain notes do as well as Circadian. **Circadian's advantage is that it stays correct when the agent's own conclusions are wrong.**

## Install

Circadian is an agent skill: `SKILL.md` plus one script that uses only the Python standard library (3.9+).

Claude Code, per project or globally:

```bash
cp -r circadian  <your-project>/.claude/skills/circadian
# or: cp -r circadian ~/.claude/skills/circadian
```

Other agents: give the agent `circadian/SKILL.md` as instructions and let it run `scripts/circadian.py`.

Start a mind in your project:

```bash
python .claude/skills/circadian/scripts/circadian.py init --library mylib=path/to/mylib.py
```

`--library` names the code that dreams are solved against. It can be a `.py` file, a sourceless `.pyc`, or a package folder. Run `init` once per project; the state lives in `.circadian/`.

## Use

- **Every task:** the agent runs `recall "<task>"` first and `record ...` after. The skill tells it how.
- **End of a session:** say "sleep" or "learn from today". The agent:
  1. reads `today`;
  2. writes dreams;
  3. runs `solve` on them;
  4. runs `admit` for the proven cards;
  5. runs `wake-up`.
- **Before new work:** "rehearse X" runs the same night on imagined problems.
- **See progress:** `status` lists the cards, and `stats` shows the day curve and night counts. `verify` re-checks every card after your code changes and retires the ones that broke.

Rules the referee enforces, whatever the agent says:
- A dream's reference answer may not import your library.
- A card needs at least 2 trusted dreams on its theme.
- A card's probe must pass against the real library.
- Every older card and trusted dream must still pass after admission; otherwise the card is rolled back.
- Probes run sandboxed: `python -I`, no secrets in the environment, 20 s timeout.

## Repository

```
circadian/          the skill (SKILL.md + scripts/circadian.py)
tests/              referee tests (python -m pytest)
experiment/         the full experiment: world, protocols, every run, scores
PAPER.md            method, results, limitations
```

## License

Apache-2.0
