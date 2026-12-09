# Circadian

**An agent architecture that gains new capabilities by dreaming.** By UnikAI Lab.

Today's language-model agents are frozen: as good on day 300 as on day 1. What passes for "learning"
is notes pasted back into a prompt. Circadian is built to have a learning curve. It works by day,
sleeps on it at night, and wakes up able to do things it could not do before, including on problems it
has never seen.

> **Status: research prototype, no results yet.** The architecture runs end to end and is tested with
> a scripted model. The first experiment with real models has not been run. Nothing here claims that it
> works until `reports/` says so.

## The idea

| Phase | Part | What it does |
|---|---|---|
| **Wake** (conscious) | Agent | Acts in the world: proposes candidate solutions with a frozen LLM, tries them on what it can see, picks with its critic, repairs from feedback |
| | Salience | Marks what gripped it: failures, struggles, surprises, recurring trouble |
| | Imagination | On purpose, rehearses work it expects to face; rehearsals become dream material too |
| **Sleep** (subconscious) | Themes | Groups what gripped it and names the *skill underneath*, not the event |
| | **Thematic Dreaming** | Same theme, different situation: new subject matter, names, details, difficulty |
| | Checking | A dream counts only when the agent's solution and the dream's plain-Python answer agree on every case |
| | Consolidation | Writes strategies and skills, admits each only if it raises first-try success on dreams it was not written from; trains the critic |
| | Protection | Rolls back tonight's changes if they make old, mastered dreams worse |

Everything the agent learns lives in a **capability store** *around* a frozen LLM: verified strategies,
importable verified skills, a learned critic, and a router that applies them. The journal of what
happened is separate and can be switched off; the store never copies episodes. The architecture is
model-agnostic: any LLM that returns text can be its cortex, dreamer or grader.

## The claim it must earn

After nights of Thematic Dreaming, the agent solves **unseen** tasks better, **with episodic memory
off**, without forgetting old skills, and beats:

- a frozen agent (no sleep),
- Reflexion-style text memory,
- sleep that replays the exact day (memorising),
- sleep on random practice (practice alone).

## Use it in your own agent

Circadian is a skill any agent can use, whatever framework or model it runs on. Three steps connect
it: **recall** what applies before a task, **record** how the task went, **sleep** at the end of a day.

```bash
pip install -e path/to/Circadian
circadian init --model groq:openai/gpt-oss-20b --library mylib=src/mylib
circadian recall "the task"
circadian record --task "the task" --tried @solution.py --failed --feedback "expected 3, got 4"
circadian sleep
```

- **Agents with a shell** (Claude Code and other coding assistants): copy `skill/circadian/` into the
  agent's skills folder (for Claude Code, `~/.claude/skills/circadian/` or `.claude/skills/circadian/`).
  `SKILL.md` tells the agent when to recall, record and sleep.
- **Agents that are programs** (LangChain, OpenAI Agents, custom loops): `from circadian import Mind`;
  see `skill/circadian/reference.md`.

With `--library`, dreams run against your real code, so what is learned is how it actually behaves.
What Circadian learns must be checkable by running Python; it is not a note-taking memory.

## First world: QuirkLib

Coding tasks against `qk`, a small library whose behaviour defies a language model's common sense
(1-based inclusive ranges, paged results, unstated units, immutable counters, a truthy "missing"
value, 0-based months). The reference the agent gets does not mention any of it. Every task has hidden
tests. Train and test use different domains, and the "combo" test joins quirks in ways never seen.

## Use

```bash
python -m pip install -e .[dev]
python -m pytest
python -m eval.run --agent circadian --model ollama:qwen2.5-coder:3b --days 6 --seeds 0 1 2
python -m eval.run --agent frozen    --model ollama:qwen2.5-coder:3b --days 6 --seeds 0 1 2
```

Backends: `ollama:<model>`, `openai:<model>@<base_url>` (any OpenAI-compatible server),
`anthropic:<model>`. A stronger model can dream while a small one acts: `--dreamer <spec>`.

## Layout

```
circadian/   llm/ wake/ sleep/ store/ worlds/ journal.py lifecycle.py mind.py cli.py
skill/       circadian/SKILL.md, reference.md: the drop-in skill
eval/        baselines.py run.py
tests/       scripted-model tests of every part and of the whole cycle
docs/        ARCHITECTURE.md
```

## License

Apache-2.0.
