"""The agents Circadian is compared with, and its ablations, all built the same way.

* ``frozen``: no sleep, no memory. As good on the last day as on the first.
* ``reflexion``: after each failure the model writes itself a note; notes similar to a new task are
  put in its prompt. Text memory, the usual way agents "learn" today.
* ``replay``: sleeps, but dreams only the exact tasks that gripped it (memorising).
* ``random``: sleeps and dreams, but about anything, not about what gripped it (any practice).
* ``circadian``: Thematic Dreaming, with salience, imagination, checking and protection.
"""

from __future__ import annotations

from circadian.features import cosine, featurize
from circadian.journal import Experience
from circadian.lifecycle import Life
from circadian.llm import LLM, LLMError
from circadian.sleep.night import SleepConfig
from circadian.store import CapabilityStore
from circadian.wake.agent import AgentConfig
from circadian.worlds import World

REFLECT = """You attempted this task and did not get it right the first time.
Task: {prompt}
{kinds}
Your code:
```python
{code}```
Result:
{feedback}

In one sentence, write a note to yourself about what to do differently next time on tasks like this."""


class ReflexionMemory:
    def __init__(self, llm: LLM, top: int = 3, threshold: float = 0.5):
        self.llm = llm
        self.top = top
        self.threshold = threshold
        self.notes: list[tuple] = []

    def learn(self, exp: Experience) -> None:
        if exp.first_passed or not exp.attempts:
            return
        first = exp.attempts[0]
        try:
            note = self.llm.generate(REFLECT.format(prompt=exp.prompt, kinds=exp.kinds, code=first.code,
                                                    feedback=first.feedback), temperature=0.2, max_tokens=100)
        except LLMError:
            return
        note = " ".join(note.split())[:300]
        if note:
            self.notes.append((featurize(exp.prompt), note))

    def recall(self, prompt: str) -> list[str]:
        query = featurize(prompt)
        scored = sorted(((cosine(query, v), n) for v, n in self.notes), key=lambda s: -s[0])
        return [n for s, n in scored[: self.top] if s >= self.threshold]


KINDS = ["frozen", "reflexion", "replay", "random", "circadian", "circadian-nosalience",
         "circadian-noimagination", "circadian-noprotector", "circadian-strategies-only",
         "circadian-skills-only", "circadian-nocritic"]


def build(kind: str, llm: LLM, world: World, seed: int, agent_config: AgentConfig, sleep_config: SleepConfig,
          imagination: int = 2, dreamer_llm: LLM | None = None, families: list[str] | None = None) -> Life:
    if kind not in KINDS:
        raise ValueError(f"unknown agent {kind!r}; choose from {KINDS}")
    sc = SleepConfig(**vars(sleep_config))
    store = CapabilityStore()
    memory = None
    imagine = 0
    if kind in ("frozen", "reflexion"):
        sc.mode = "none"
        memory = ReflexionMemory(llm) if kind == "reflexion" else None
    elif kind in ("replay", "random"):
        sc.mode = kind
    else:
        sc.mode = "thematic"
        imagine = imagination
        if kind == "circadian-nosalience":
            sc.use_salience = False
        elif kind == "circadian-noimagination":
            imagine = 0
        elif kind == "circadian-noprotector":
            sc.use_protector = False
        elif kind == "circadian-strategies-only":
            sc.learn_skills = False
        elif kind == "circadian-skills-only":
            sc.learn_strategies = False
        elif kind == "circadian-nocritic":
            sc.learn_critic = False
            store.use_critic = False
    return Life(llm, world, agent_config, sc, store, dreamer_llm=dreamer_llm, memory=memory,
                imagination=imagine, seed=seed, families=families)
