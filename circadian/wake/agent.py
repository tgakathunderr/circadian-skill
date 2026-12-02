"""The waking agent: proposes candidate solutions with the frozen LLM, tries them on the example it
can see, picks with the critic, and repairs from feedback. Everything it learned reaches it through the
capability store; the journal only records what happened."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from ..journal import Attempt, Experience
from ..llm import LLM, LLMError, extract_code
from ..llm.base import submission
from ..store import CapabilityStore
from ..worlds import Task, World

SYSTEM = ("You are a careful Python programmer. Write a function `solve` that uses the qk library. "
          "Reply with one ```python code block holding the complete solution, imports included. "
          "Do not include example usage or tests.")


@dataclass
class AgentConfig:
    candidates: int = 3        # proposals per round
    rounds: int = 2            # rounds of repair after seeing the example's result
    temperature: float = 0.8   # for proposals after the first
    first_temperature: float = 0.2
    max_tokens: int = 600


class WakeAgent:
    def __init__(self, llm: LLM, world: World, store: CapabilityStore, config: AgentConfig | None = None,
                 recall: Callable[[str], list[str]] | None = None):
        self.llm = llm
        self.world = world
        self.store = store
        self.config = config or AgentConfig()
        self.recall = recall          # episodic recall; only memory baselines use it

    def prompt(self, task: Task, cards) -> str:
        parts = [self.world.reference()]
        skills = [c for c in cards if c.kind == "skill"]
        strategies = [c for c in cards if c.kind == "strategy"]
        if skills:
            parts.append("You can also `import skills`, a module of verified helpers:\n"
                         + "\n".join(c.skill_api() for c in skills))
        if strategies:
            parts.append("What you know about using qk:\n" + "\n".join(f"- {c.text}" for c in strategies))
        if self.recall:
            notes = self.recall(task.prompt)
            if notes:
                parts.append("Notes from earlier attempts:\n" + "\n".join(f"- {n}" for n in notes))
        example = self.world.example(task) if hasattr(self.world, "example") else ""
        parts.append(f"Task: {task.prompt}\n{example}\nWrite:\n{task.signature}")
        return "\n\n".join(parts)

    def _propose(self, prompt: str, n: int) -> list[str]:
        codes = []
        for i in range(n):
            try:
                reply = self.llm.generate(prompt, system=SYSTEM, max_tokens=self.config.max_tokens,
                                          temperature=self.config.first_temperature if i == 0
                                          else self.config.temperature)
            except LLMError as err:
                reply = f"# model error: {err}"
            codes.append(submission(extract_code(reply)))
        return codes

    def solve(self, task: Task, day: int = 0, imagined: bool = False) -> Experience:
        cards = self.store.for_task(task.prompt)
        base = self.prompt(task, cards)
        files = self.store.files()
        attempts, pool = [], []
        prompt = base
        for _ in range(1 + self.config.rounds):
            tried = []
            for code in dict.fromkeys(self._propose(prompt, self.config.candidates)):
                outcome = self.world.check(task, code, extra_files=files)
                tried.append((code, outcome, self.store.score(task.prompt, code)))
                pool.append([code, outcome.passed])
            code, outcome, predicted = max(tried, key=lambda t: (t[1].visible_passed, t[2]))
            attempts.append(Attempt(code, predicted, outcome.visible_passed, outcome.passed, outcome.feedback))
            if outcome.visible_passed:
                break
            prompt = (f"{base}\n\nYour previous solution:\n```python\n{code}```\nResult:\n{outcome.feedback}\n"
                      "Find what is wrong and write a corrected solution.")
        return Experience(task_id=task.id, family=task.family, prompt=task.prompt, kinds=task.signature,
                          example=self.world.example(task), attempts=attempts, imagined=imagined, day=day,
                          cards_used=[c.id for c in cards], pool=pool)
