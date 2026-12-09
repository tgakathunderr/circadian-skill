"""Strategies, skills and the router that decides which apply to a task.

* A **strategy** is compiled procedural guidance for one theme ("to take the first n records, call
  rows(1, n)"). It is admitted only after it beats "no strategy" on checked dreams it was not written
  from, and retired if it stops helping.
* A **skill** is a verified, reusable function the agent can import and call. Same admission rule.
* The **router** matches a new task to the themes whose cards apply. Each card keeps a centroid of
  the tasks it has helped with, and the centroid moves as it helps with more.
"""

from __future__ import annotations

import ast
from dataclasses import dataclass, field

import numpy as np

from ..features import cosine, featurize


@dataclass
class Card:
    id: str
    theme: str
    text: str                     # strategy guidance, or a skill's source code
    kind: str                     # "strategy" or "skill"
    centroid: np.ndarray
    night: int
    gain: float = 0.0             # measured improvement when admitted
    uses: int = 0
    helped: int = 0
    active: bool = True
    history: list = field(default_factory=list)

    def absorb(self, prompt: str, rate: float = 0.2) -> None:
        """Move the centroid toward a task this card helped with."""
        self.centroid = (1 - rate) * self.centroid + rate * featurize(prompt)

    def skill_api(self) -> str:
        """One line per public function: its signature and first docstring line."""
        try:
            tree = ast.parse(self.text)
        except SyntaxError:
            return ""
        lines = []
        for node in tree.body:
            if isinstance(node, ast.FunctionDef) and not node.name.startswith("_"):
                args = ", ".join(a.arg for a in node.args.args)
                doc = (ast.get_docstring(node) or "").splitlines()
                lines.append(f"skills.{node.name}({args})" + (f": {doc[0]}" if doc else ""))
        return "\n".join(lines)


class Router:
    # 0.55 separates QuirkLib families: same-family prompts sit above it 95% of the time,
    # other-family prompts below it 99% of the time (hashed features, measured on 120 train tasks).
    def __init__(self, threshold: float = 0.55, top: int = 2):
        self.threshold = threshold
        self.top = top

    def route(self, prompt: str, cards: list[Card]) -> list[Card]:
        query = featurize(prompt)
        scored = sorted(((cosine(query, c.centroid), c) for c in cards if c.active),
                        key=lambda sc: -sc[0])
        out, per_kind = [], {"strategy": 0, "skill": 0}
        for score, card in scored:
            if score < self.threshold or per_kind[card.kind] >= self.top:
                continue
            per_kind[card.kind] += 1
            out.append(card)
        return out


def skills_module(cards: list[Card], header: str = "") -> str:
    """The importable ``skills.py`` built from active skill cards."""
    parts = [header] if header else []
    parts += [c.text.strip() + "\n" for c in cards if c.kind == "skill" and c.active]
    return "\n\n".join(parts)
