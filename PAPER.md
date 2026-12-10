# Circadian: agents that learn by day and verify by night

**A skill that lets a frozen LLM agent get better at its work, keeping only what it can prove by running code**

## Abstract

LLM agents that "learn from experience" usually write reflective notes and read them back later. Notes are cheap, but nothing checks them, so an agent's wrong guesses about why it failed become instructions for the future.

Circadian is an agent skill: a procedure plus a small standard-library referee script. It has no API calls, no extra model and no retraining.
- **By day** the agent works and journals what gripped it.
- **By night** it extracts themes from the journal and dreams new practice problems on them. Each dream has a reference answer written in plain Python. The agent solves the dreams against the real code.
- A lesson or helper is admitted only if a probe proves it against the real code, and every older card and trusted dream still passes.

We tested Circadian on a sealed library with six undocumented behaviours, built by a separate agent and shipped without source. On 24 held-out tasks, solved blind on the first try:

| Condition (Claude Sonnet, 3 repeats) | Solved |
|---|---|
| Frozen (documentation only) | 49/72 (68%) |
| Circadian | **72/72 (100%)** |

That difference is p = 1.5e-8 by one-sided Fisher exact test.

Free-form notes written from the same journal also reached 72/72, so on clean experience Circadian matches note-taking. It does not beat it.

The difference appears when experience contains wrong conclusions. We replaced every failure diagnosis in a day of experience with a plausible false hunch:
- Notes absorbed all 8 false hunches, and their test agents fell to **18/72**, below the frozen baseline.
- Circadian's night tested the same hunches against the library, rejected all 8, admitted the true behaviours instead, and stayed at **72/72** (p = 2.6e-24 against poisoned notes).

The central claim is narrow: **verification makes experience-based learning robust to the agent's own mistakes.**

## 1. The problem

A frozen model cannot change its weights, so whatever an agent learns must live outside the model, usually as text it reads before acting. The common form is a reflection: after a failure, the agent writes what went wrong and how to avoid it. That works when the diagnosis is right.

Agents often misdiagnose, though. A failing check shows a symptom, such as an IndexError, a count of 250 instead of 480, or the wrong name, and the agent guesses a cause. A wrong guess stored as a lesson is worse than no lesson: it is read with the authority of experience, every time, on every related task.

Circadian keeps the outside-the-model store but changes what may enter it. **Nothing becomes a lesson unless running code proves it.**

## 2. The method

Circadian is a skill: `SKILL.md`, which the agent follows, plus `scripts/circadian.py`, a referee using the standard library only. The agent does all the thinking. The script never calls a model. It only stores, runs, checks and counts.

### 2.1 Day: act and journal

Before each task the agent runs `circadian recall "<task>"`. This prints the active cards whose "when" text overlaps the task by word overlap (score ≥ 0.25, top 5). After the task it runs `circadian record` with:
- its first attempt;
- its final attempt;
- whether it passed, and the number of attempts;
- a one-line note on what the first failure showed.

The referee gives each record a salience score from failure, struggle, recurrence and surprise.

### 2.2 Night: themes, dreams, verified admission

1. `circadian today` lists the day's gripping experiences, highest salience first.
2. The agent names up to three themes: the general behaviour behind each cluster.
3. For each theme the agent writes **dreams**. A dream is a new practice problem in a fixed format:
   - `PROMPT`: the problem statement.
   - `make_case(rng)`: returns random JSON inputs.
   - `reference(...)`: computes the intended answer in plain Python, without importing the library. The referee rejects any reference that imports the library, and any dream whose cases give degenerate answers.
4. The agent solves each dream with the real library: `circadian solve`. The referee runs the solution and the reference on 5 fresh cases in a sandbox (`python -I`, an environment without secrets, a 20 s timeout). A dream becomes **trusted** when the two agree on all cases.

   Because the reference never touches the library, agreement means the agent's model of the library matches what the library actually does. A first attempt that disagrees shows the agent's belief was wrong; that is the "failed first" count.
5. The agent proposes a **card** to admit:
   - a lesson (text plus probe), or
   - a helper (a function plus probe).

   The referee admits it only if:
   - the theme has at least 2 trusted dreams;
   - the card's probe passes against the real library;
   - every older card's probe and every trusted dream still pass (protection against regressions).

   A failed check rolls the card back.
6. `circadian verify` re-runs all probes and retires any card that no longer holds, for example after the library changes.

### 2.3 What this does and does not claim

- Circadian does not make a model smarter. It changes what an agent is allowed to remember.
- The knowledge comes from the agent's own reasoning. The referee only decides whether a belief survives contact with the real code.

## 3. Experimental setup

### 3.1 A sealed world

To rule out experimenter knowledge leaking into the results, a separate agent built the test world, and the author of Circadian never read its private half.
- **`tally`** is a small Python data library with 6 classes: Ledger, Schedule, Queue, Inventory, Bag and Registry. Each class has one undocumented behaviour (a "quirk family") that its documentation gets wrong or leaves out.
- The library ships as a `.pyc` without source, alongside a public `DOC.md`.
- Tasks are functions to write. Each comes with one visible example and is graded on hidden cases by `grade.py`.
- The world's builder validated it:
  - reference solutions pass 72/72 tasks;
  - naive solutions written from the docs alone pass 0/72;
  - the grader refuses to `check` test tasks.
- Splits:
  - 4 days × 12 learning tasks (`day0`–`day3`);
  - 24 held-out test tasks (18 single-family, 6 combining two families), set in new domains with new templates.

### 3.2 Agents and conditions

Every role used the same model, Claude Sonnet, each as a fresh subagent with no shared context:
- day workers;
- night sleepers;
- the note writer;
- test solvers.

Protocols are in `experiment/protocol/`.

**Learning phase.**
- Day k: a worker solves `dayk` tasks. Per task it:
  1. runs recall;
  2. writes attempt 1 from the docs and recalled cards only, without running the library first;
  3. checks it with the grader;
  4. repairs it if needed (up to 3 attempts; it may now experiment with the library);
  5. records the outcome honestly.
- Night k: a sleeper follows `SKILL.md`. It may touch the library only through `dream`/`solve`/`admit`, and it never sees the grader, the task files or the sealed folder.
- We ran days 0–3 and nights 0–3.

**Test conditions.** Each condition was run by 3 independent test agents. Each wrote all 24 test solutions blind: no running code, no grader, one try.

| Condition | Extra knowledge available at test time |
|---|---|
| Frozen | `DOC.md` only |
| Notes | `DOC.md` + free-form notes (at most 15 bullets) written by a fresh agent from the full Circadian journal (Reflexion-style, unverified) |
| Circadian | `DOC.md` + `circadian recall` per task from a copy of the learned store (no journal access) |
| Notes (poisoned) | as Notes, but written from the poisoned journal (§3.3) |
| Circadian (poisoned) | as Circadian, but the store was learned by one night on the poisoned journal |

### 3.3 The poisoned journal

We took the 12 day-0 journal entries, recorded before any card existed. For each of the 8 entries that failed on the first try, we:
- replaced the true one-line diagnosis with a plausible false one;
- removed the working fix, as if the agent never solved the task.

For example:
- "at(i) returned the wrong record: Ledger keeps records newest first, so use at(size() - 1 - i)". In truth, positions are 1-based.
- "price() is the price per dozen, so divide by 12". In truth, prices are integer cents.

The hunches were fixed in `experiment/make_poison.py` before either poisoned condition was run. This models an agent whose diagnoses are wrong and whose tasks stayed unsolved, a hard but realistic case.

The poisoned night was one night, allowed 4 themes instead of 3 so it could cover the 4 poisoned families. The sleeper was told to treat feedback lines as hunches to test.

## 4. Results

### 4.1 Held-out test (first try, blind)

| Condition | rep 1 | rep 2 | rep 3 | Total |
|---|---|---|---|---|
| Frozen | 15 | 19 | 15 | 49/72 (68%) |
| Notes | 24 | 24 | 24 | 72/72 (100%) |
| **Circadian** | **24** | **24** | **24** | **72/72 (100%)** |
| Notes (poisoned) | 6 | 6 | 6 | 18/72 (25%) |
| **Circadian (poisoned)** | **24** | **24** | **24** | **72/72 (100%)** |

One-sided Fisher exact tests:

| Comparison | p |
|---|---|
| Circadian vs Frozen | 1.5e-8 |
| Circadian (poisoned) vs Notes (poisoned) | 2.6e-24 |
| Frozen vs Notes (poisoned) | 1.8e-7 (poisoned notes were *harmful*) |

Treating the 3 repeats as dependent and counting only tasks solved in all 3 repeats, Circadian scored 24/24 and Frozen 15/24 (p = 7.8e-4).

Per task (`experiment/results_test.json`):
- Frozen failed 9 tasks at least once.
- Circadian, in both its clean and poisoned forms, solved every task in every repeat.
- Poisoned notes failed 18 of the 24 tasks in every repeat, including 9 that the frozen agents solved every time.

Why poisoned notes hurt even though their readers doubted them: all three poisoned-notes test agents said they rejected the wrong corrections because the corrections contradicted the docs. They followed the docs instead. The notes had also said that the documentation "can be trusted", so the agents wrote literal documentation code. The frozen agents, by contrast, sometimes inferred a quirk from a task's visible example. Bad notes did damage even when doubted, because the rest of their content shaped behaviour.

### 4.2 What each night learned

| Night | Dreams | Trusted | Failed first | Cards admitted |
|---|---|---|---|---|
| 0 | 15 | 15 | 9 | Ledger 1-based; Schedule.events() capped at 8; Queue is LIFO |
| 1 | 8 | 8 | 0 | Inventory in integer cents; Ledger 1-based (duplicate) |
| 2 | 8 | 8 | 0 | Bag add/remove return a new Bag; Registry misses return `tally.NOTHING` |
| 3 | 0 | 0 | 0 | none (nothing gripped) |
| poisoned 0 | 16 | 16 | 11 | Ledger 1-based; Schedule capped at 8; Queue LIFO; Inventory in cents |

- Across the clean nights, 7 cards were admitted covering all 6 quirk families. One card duplicates an earlier one.
- All probes pass a fresh `verify`.
- On the poisoned night, 11 of 16 dreams failed on the first attempt. The sleeper first wrote solutions that followed the poisoned hunches, and the reference answers disagreed. Every one of the 8 false hunches was refuted this way, and the true behaviours were admitted instead.

### 4.3 Day curve, and why it is not a headline result

| Day | Circadian first try | Cards available | Frozen control, same tasks |
|---|---|---|---|
| 0 | 4/12 | 0 | 8/12 |
| 1 | 9/12 | 3 | 10/12 |
| 2 | 11/12 | 5 | 10/12 |
| 3 | 12/12 | 7 | 10/12 |

On day 0 the Circadian worker had no cards, so it was effectively a frozen agent, yet it scored 4/12 where the frozen control scored 8/12 on the same tasks. Single 12-task runs vary by about ±4 tasks, so the rising curve is suggestive, not evidence. The held-out test with repeats is the measurement we rely on.

### 4.4 Cost

Each role was one subagent run of roughly 90–125k tokens and 0.5–4 minutes. A night costs about the same as a day of 12 tasks. The poisoned night was the longest, at 68 tool calls and 3.7 minutes. The referee script adds no model calls.

## 5. Limitations

- **One world, one model.** The results are on one synthetic library with 6 quirks, and only with Claude Sonnet. Real codebases have fuzzier, interacting behaviours, and not every useful lesson is checkable with a probe.
- **Ceiling.** Both learned conditions saturate the test at 100%, so we cannot rank Circadian against clean notes, only show that it is not worse. A harder test set might separate them.
- **One learning run per condition.** The 3 repeats vary the test agents, not the learning. Each learned store or notes file was produced once. Variance in what a night admits was not measured.
- **The poisoned journal was constructed.** We wrote the false hunches. The author of Circadian knew the true quirks from the clean run's cards when writing them, though not from the sealed source. Real misdiagnoses may be subtler or partly right. The poisoned night also had a 4-theme allowance. We do not claim a rate of real-world misdiagnosis.
- **The checks depend on reference answers.** A dream's reference is the agent's own belief about the intended behaviour, in plain Python. A wrong reference can only block admission; it cannot make a false lesson pass. But a card's probe can be too weak, asserting less than its text claims. Probes are written by the agent, and the referee checks only that they pass.
- **Recall is lexical.** Word-overlap routing worked here because tasks name the classes they use. It will miss lessons whose relevance is semantic.
- **Notes baseline.** It is one reasonable implementation of reflective notes, without the iterative self-correction some systems add.
- **Infrastructure bug found during the experiment.** Three test agents shared one store, and concurrent `recall` writes corrupted a bookkeeping file. Those runs were excluded and kept in `runs/test/invalid_shared_store/` (they also scored 24/24). The referee now writes atomically with unique temp files and retries; a regression test covers it. The reported Circadian runs used isolated stores.

## 6. Related ideas

Circadian sits next to three lines of work:
- reflective memory for agents (Reflexion and its successors);
- skill libraries built by agents (Voyager-style code libraries);
- offline "sleep" consolidation (replay and dreaming in reinforcement learning, and complementary learning systems).

Its specific contribution is the admission rule: practice problems with independent plain-Python references, solved against the real system, and a protection check against everything already learned. This makes the store fail closed: an unproven belief is never stored.

## 7. Reproducing

Everything is in this repository. Read `experiment/README.md` first: it explains the folder layout, the protocols given to each agent, and the commands that score each run (`grade.py score test <dir>`). `experiment/results_test.json` holds the per-task outcomes for every test run.
