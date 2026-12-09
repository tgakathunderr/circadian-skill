"""The capability store: what the agent is able to do, held outside the frozen language model.

It contains strategies and skills (each admitted only after a measured gain on checked dreams), the
router that applies them, and the critic. It never holds episodes; the journal does that, and the
journal can be switched off without touching this store.
"""

from __future__ import annotations

import copy
import json
from pathlib import Path

import numpy as np

from .cards import Card, Router, skills_module
from .critic import Critic


class CapabilityStore:
    def __init__(self, use_strategies: bool = True, use_skills: bool = True, use_critic: bool = True,
                 use_router: bool = True):
        self.cards: list[Card] = []
        self.critic = Critic()
        self.router = Router()
        self.use_strategies = use_strategies
        self.use_skills = use_skills
        self.use_critic = use_critic
        self.use_router = use_router

    # ---- reading -----------------------------------------------------------------------------
    def active(self, kind: str | None = None) -> list[Card]:
        allowed = {"strategy": self.use_strategies, "skill": self.use_skills}
        return [c for c in self.cards if c.active and allowed[c.kind] and (kind is None or c.kind == kind)]

    def for_task(self, prompt: str) -> list[Card]:
        cards = self.active()
        if not cards:
            return []
        if not self.use_router:
            return cards
        return self.router.route(prompt, cards)

    def files(self, header: str = "") -> dict[str, str]:
        """Extra files placed beside a solution so it can ``import skills``."""
        return {"skills.py": skills_module(self.active("skill"), header)}

    def score(self, prompt: str, code: str) -> float:
        return self.critic.predict(prompt, code) if self.use_critic else 0.5

    # ---- changing ----------------------------------------------------------------------------
    def add(self, card: Card) -> None:
        self.cards.append(card)

    def retire(self, card_id: str, reason: str) -> None:
        for card in self.cards:
            if card.id == card_id:
                card.active = False
                card.history.append(f"retired: {reason}")

    def clone(self) -> "CapabilityStore":
        return copy.deepcopy(self)

    def summary(self) -> dict:
        return {"strategies": len(self.active("strategy")), "skills": len(self.active("skill")),
                "retired": sum(not c.active for c in self.cards), "critic_examples": self.critic.trained_on}

    # ---- persistence -------------------------------------------------------------------------
    def save(self, folder: Path) -> None:
        folder.mkdir(parents=True, exist_ok=True)
        rows = []
        for c in self.cards:
            row = {k: v for k, v in vars(c).items() if k != "centroid"}
            rows.append(row)
        (folder / "cards.json").write_text(json.dumps(rows, indent=1), encoding="utf-8")
        np.savez(folder / "vectors.npz", centroids=np.stack([c.centroid for c in self.cards])
                 if self.cards else np.zeros((0, 1)), **self.critic.state())

    @classmethod
    def load(cls, folder: Path, **flags) -> "CapabilityStore":
        store = cls(**flags)
        rows = json.loads((folder / "cards.json").read_text(encoding="utf-8"))
        data = np.load(folder / "vectors.npz")
        store.cards = [Card(centroid=data["centroids"][i], **row) for i, row in enumerate(rows)]
        store.critic.load({k: data[k] for k in ("w1", "b1", "w2", "b2", "trained_on")})
        return store


__all__ = ["CapabilityStore", "Card", "Critic", "Router"]
