"""What a world must offer Circadian: tasks, a reference for the agent, and a checker."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Task:
    """One problem. ``cases`` are inputs; ``expected`` the right outputs; case 0 is shown to the agent."""

    id: str
    family: str          # ground-truth theme, for analysis only; the agent never sees it
    split: str           # "train", "heldout" or "dream"
    prompt: str
    signature: str
    cases: tuple
    expected: tuple
    meta: dict = field(default_factory=dict)

    @property
    def visible_case(self) -> int:
        return 0


@dataclass(frozen=True)
class Outcome:
    """The result of checking a solution."""

    passed: bool                 # every hidden case correct
    fraction: float              # share of hidden cases correct
    visible_passed: bool
    feedback: str                # what the agent is told: the visible case, and an error if any
    error: str | None = None


class World(ABC):
    name: str = "world"
    subject: str = "Python"      # what the agent works with, as prompts name it ("qk", "the billing API")

    def system(self) -> str:
        """The system prompt for writing a solution."""
        return ("You are a careful Python programmer. Write a function `solve`. Reply with one ```python "
                "code block holding the complete solution, imports included. Do not include example usage "
                "or tests.")

    def raw_kinds(self) -> str:
        """How dream inputs are built from raw data, if the world builds them."""
        return ""

    def dream_format(self) -> str:
        """How a dreamed problem must be written, with a worked example."""
        raise NotImplementedError

    def compile_dream(self, source: str, task_id: str, seed: int, meta: dict | None = None) -> Task | str:
        """Turn a dreamed problem into a checkable task, or return why it is unusable."""
        raise NotImplementedError

    def skill_header(self) -> str:
        """Lines placed at the top of the importable ``skills.py``."""
        return ""

    def skill_rules(self) -> str:
        """What a learned skill may use."""
        return "Use only the Python standard library."

    @abstractmethod
    def reference(self) -> str:
        """The documentation the agent gets."""

    @abstractmethod
    def tasks(self, split: str, n: int, seed: int) -> list[Task]:
        """``n`` tasks from ``split`` ("train" or "heldout"), reproducible from ``seed``."""

    @abstractmethod
    def check(self, task: Task, code: str, extra_files: dict[str, str] | None = None) -> Outcome:
        """Run ``code`` on every case of ``task``; ``extra_files`` sit beside it (e.g. ``skills.py``)."""

    def example(self, task: Task) -> str:
        """The part of the task the agent can see before trying."""
        return ""
