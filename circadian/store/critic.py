"""The critic: a small learned model that predicts whether a candidate solution will succeed.

It is trained each night on checked outcomes (dreams and the day's real attempts) and drives the
wake agent's choice between candidates. It is parametric capability, not a record of events: it holds
weights, not episodes.
"""

from __future__ import annotations

import numpy as np

from ..features import DIM, featurize


def features(prompt: str, code: str) -> np.ndarray:
    return np.concatenate([featurize(code, prefix="c"), 0.5 * featurize(prompt, prefix="p")])


class Critic:
    def __init__(self, hidden: int = 32, seed: int = 0):
        rng = np.random.default_rng(seed)
        self.w1 = rng.normal(0, 0.05, (2 * DIM, hidden)).astype(np.float32)
        self.b1 = np.zeros(hidden, dtype=np.float32)
        self.w2 = rng.normal(0, 0.05, hidden).astype(np.float32)
        self.b2 = np.float32(0.0)
        self.trained_on = 0

    @property
    def ready(self) -> bool:
        return self.trained_on >= 8

    def _forward(self, x):
        h = np.tanh(x @ self.w1 + self.b1)
        return h, 1.0 / (1.0 + np.exp(-(h @ self.w2 + self.b2)))

    def predict(self, prompt: str, code: str) -> float:
        """Probability of success; 0.5 until the critic has been trained."""
        if not self.ready:
            return 0.5
        return float(self._forward(features(prompt, code)[None, :])[1][0])

    def fit(self, examples: list[tuple[str, str, bool]], epochs: int = 200, lr: float = 0.5,
            l2: float = 1e-4) -> float:
        """Train on (prompt, code, succeeded). Returns training accuracy."""
        if len({ok for _, _, ok in examples}) < 2:
            return 0.0
        x = np.stack([features(p, c) for p, c, _ in examples])
        y = np.asarray([float(ok) for _, _, ok in examples], dtype=np.float32)
        pos = y.mean()
        weight = np.where(y > 0, 0.5 / pos, 0.5 / (1 - pos)).astype(np.float32)
        n = len(y)
        for _ in range(epochs):
            h, p = self._forward(x)
            g = (p - y) * weight / n
            gw2 = h.T @ g + l2 * self.w2
            gb2 = g.sum()
            gh = np.outer(g, self.w2) * (1 - h * h)
            gw1 = x.T @ gh + l2 * self.w1
            gb1 = gh.sum(0)
            self.w2 -= lr * gw2
            self.b2 -= lr * gb2
            self.w1 -= lr * gw1
            self.b1 -= lr * gb1
        self.trained_on = n
        return float(((self._forward(x)[1] > 0.5) == (y > 0.5)).mean())

    def state(self) -> dict:
        return {"w1": self.w1, "b1": self.b1, "w2": self.w2, "b2": np.float32(self.b2),
                "trained_on": np.int64(self.trained_on)}

    def load(self, state: dict) -> None:
        self.w1, self.b1, self.w2 = state["w1"], state["b1"], state["w2"]
        self.b2, self.trained_on = np.float32(state["b2"]), int(state["trained_on"])
