"""The journal: the day's experiences and imaginings, each with how strongly it gripped the agent.

This is Circadian's only episodic memory. Sleep reads it; the capability store never copies it. It can
be switched off at test time to show that what the agent learned is capability, not recall.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path


@dataclass
class Attempt:
    code: str
    predicted: float          # critic's predicted chance of success
    visible_passed: bool
    passed: bool              # hidden truth; used for scoring and sleep, never shown during the task
    feedback: str


@dataclass
class Experience:
    task_id: str
    family: str               # ground truth, for analysis only
    prompt: str
    kinds: str                # the signature, e.g. "def solve(table, n):"
    example: str
    attempts: list[Attempt]
    imagined: bool = False
    day: int = 0
    salience: float = 0.0
    reasons: list[str] = field(default_factory=list)
    cards_used: list[str] = field(default_factory=list)
    pool: list = field(default_factory=list)   # every candidate tried: [code, passed]

    @property
    def passed(self) -> bool:
        return bool(self.attempts) and self.attempts[-1].passed

    @property
    def first_passed(self) -> bool:
        return bool(self.attempts) and self.attempts[0].passed


class Journal:
    def __init__(self):
        self.entries: list[Experience] = []

    def add(self, exp: Experience) -> None:
        self.entries.append(exp)

    def day(self, day: int) -> list[Experience]:
        return [e for e in self.entries if e.day == day]

    @classmethod
    def load(cls, path: Path) -> "Journal":
        journal = cls()
        if path.exists():
            for line in path.read_text(encoding="utf-8").splitlines():
                if line.strip():
                    row = json.loads(line)
                    row["attempts"] = [Attempt(**a) for a in row["attempts"]]
                    journal.add(Experience(**row))
        return journal

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", encoding="utf-8") as f:
            for e in self.entries:
                f.write(json.dumps(asdict(e)) + "\n")
