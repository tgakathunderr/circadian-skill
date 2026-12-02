# The Circadian architecture

This is the architecture, independent of any language or model. The code in `circadian/` is one
implementation.

## Commitments

1. **The language model is frozen.** Circadian never changes its weights. Any model that returns text
   can be used, local or hosted.
2. **Learning lives around the model**, in a capability store of parametric or executable parts.
3. **Capability, not recall.** The store holds no episodes. The journal holds episodes and can be
   switched off; what the agent learned must survive that.
4. **Nothing is learned on faith.** Every dream is checked; every change to the store must show a
   measured gain on material it was not derived from, and must not make old skills worse.

## The cycle

```
            ┌────────────── WAKE ───────────────┐      ┌──────────────── SLEEP ─────────────────┐
 task ──▶ propose K ─▶ try on visible example ─▶ pick (critic) ─▶ repair ─▶ journal + salience
            ▲                                                         │
            │                         imagination (rehearse expected work) ──▶ journal
            │                                                         ▼
            │      salient experiences ─▶ group ─▶ name the theme ─▶ dream new situations
            │                                                         │
            │      live each dream ─▶ check (two independent routes agree) ─▶ trusted dreams
            │                                                         │
            │      propose strategy + skill ─▶ gate on held-back dreams ─▶ protect old dreams
            └──────────────────── capability store ◀──────── admit │ train critic
```

## Wake

- **Propose:** the frozen model writes K candidates; the first at low temperature, the rest varied.
- **Try:** each candidate runs on the part of the task the agent can see (its example).
- **Pick:** among candidates, those that pass the visible example come first; the critic ranks within.
- **Repair:** if none passes, the agent sees the result and tries again, up to R rounds.
- **Salience:** failure, struggle (failed first, then fixed), surprise (the critic's prediction was
  wrong) and recurrence (the same kind of trouble again today) raise how much an experience grips.
- **Imagination:** in the evening the agent rehearses problems like the work it expects next; these
  are lived like dreams and journalled as imagined experiences, so they can feed the night.

## Sleep

- **Themes:** the most salient experiences are grouped by similarity of task, code and feedback; the
  model names each group's underlying skill or difficulty, never the specific event.
- **Thematic Dreaming:** for each theme, the model writes new problems that keep the difficulty and
  change the situation. Each dream gives its prompt, its input kinds, a case generator, and a reference
  answer computed from raw data in plain code, without the library being learned.
- **Checking:** the agent lives each dream. A dream is trusted only if some solution of the agent's,
  going through the real library, agrees with the reference on every case. The reference encodes the
  intent; the library supplies the behaviour; neither depends on what the agent believes.
- **Consolidation:** trusted dreams are split. From one half, the model writes a strategy (a concrete
  lesson about how the library behaves) and a skill (a reusable, importable helper). Each is admitted
  only if it raises first-try success on the other half. The critic is retrained on every checked
  attempt, tonight's and the day's.
- **Protection:** if tonight's admissions lower first-try success on a sample of older trusted dreams,
  they are retired.

## The capability store

| Part | Form | Learned from | Used by |
|---|---|---|---|
| Strategy | short guidance | contrast of failed and working attempts on trusted dreams | the prompt, when routed |
| Skill | importable verified function | working solutions on trusted dreams | the agent's code, when routed |
| Critic | small neural network over hashed code and task features | every checked attempt | choosing between candidates; surprise |
| Router | per-card centroid in task space | the tasks each card helped on | deciding which cards a task sees |

## What a world must provide

A reference for the agent, task streams for training and held-out testing, a checker, and a way to
compile a dreamed problem into a checkable task whose truth does not depend on the agent.
