"""One night of sleep: themes -> dreams -> rehearsal -> checking -> consolidation -> protection.

Nothing enters the capability store on faith. A dream counts only if the agent's solution and the
dream's plain-Python answer agree on every case (two independent routes to the truth). A new strategy
or skill is admitted only if it raises first-try success on checked dreams it was not written from,
and tonight's changes are rolled back if they make old, already-mastered dreams worse.
"""

from __future__ import annotations

import ast
import random
import time
from dataclasses import dataclass, field

import numpy as np

from ..features import featurize
from ..journal import Experience
from ..llm import LLM, LLMError, extract_code
from ..store import CapabilityStore, Card
from ..wake.agent import AgentConfig, WakeAgent
from ..worlds import Task, World
from .dreamer import Dreamer, replay
from .themes import Theme, extract


@dataclass
class SleepConfig:
    mode: str = "thematic"        # "thematic", "replay", "random" or "none"
    max_themes: int = 3
    dreams_per_theme: int = 8
    use_salience: bool = True
    use_protector: bool = True
    learn_strategies: bool = True
    learn_skills: bool = True
    learn_critic: bool = True
    min_gain: int = 1
    protect_sample: int = 6
    critic_window: int = 3000


@dataclass
class NightReport:
    night: int
    themes: list = field(default_factory=list)
    dreams: int = 0
    trusted: int = 0
    rejected_dreams: int = 0
    admitted: list = field(default_factory=list)
    declined: list = field(default_factory=list)
    rolled_back: list = field(default_factory=list)
    critic_accuracy: float | None = None
    seconds: float = 0.0


STRATEGY_PROMPT = """You practised this theme: {theme}

Attempts that FAILED on problems of this kind:
{failed}

Attempts that WORKED:
{worked}

Write one or two short lessons about how {subject} actually behaves that explain the difference, so you get it
right the first time. Be concrete about the {subject} calls and their arguments. Do not mention particular
names, fields or data from these problems. Reply with the lessons only, one per line."""

SKILL_PROMPT = """You practised this theme: {theme}

These solutions WORKED:
{worked}

Write one reusable helper function, with a one-line docstring, that does the {subject} part of this kind of
problem correctly and is general enough to reuse on other problems of this theme. {rules}
Give it a descriptive snake_case name.
Reply with one ```python block."""


def _code_block(code: str, limit: int = 600) -> str:
    return "```python\n" + code.strip()[:limit] + "\n```"


class Sleep:
    def __init__(self, llm: LLM, world: World, store: CapabilityStore, agent_config: AgentConfig,
                 config: SleepConfig | None = None, dreamer_llm: LLM | None = None, seed: int = 0):
        self.llm = llm
        self.world = world
        self.store = store
        self.agent_config = agent_config
        self.config = config or SleepConfig()
        self.dreamer = Dreamer(dreamer_llm or llm, world)
        self.rng = random.Random(seed)
        self.bank: list[Task] = []                         # checked dreams, for protection
        self.critic_data: list[tuple[str, str, bool]] = []

    # ---- helpers -----------------------------------------------------------------------------
    def _agent(self, store: CapabilityStore, gate: bool = False) -> WakeAgent:
        if gate:
            cfg = AgentConfig(candidates=1, rounds=0, first_temperature=0.0,
                              max_tokens=self.agent_config.max_tokens)
            return WakeAgent(self.llm, self.world, store, cfg)
        return WakeAgent(self.llm, self.world, store, self.agent_config)

    def _first_try(self, store: CapabilityStore, tasks: list[Task]) -> int:
        agent = self._agent(store, gate=True)
        return sum(agent.solve(t).first_passed for t in tasks)

    # ---- the night ---------------------------------------------------------------------------
    def night(self, today: list[Experience], tasks_by_id: dict[str, Task], night: int) -> NightReport:
        start = time.time()
        report = NightReport(night)
        cfg = self.config
        if cfg.mode == "none":
            return report
        before = self.store.clone()

        if cfg.mode == "random":
            themes: list[Theme | None] = [None] * cfg.max_themes
        else:
            themes = extract(self.llm, today, night, cfg.max_themes, cfg.use_salience, self.rng,
                             self.world.subject)

        trusted_tonight: list[Task] = []
        for k, theme in enumerate(themes):
            rejected_before = len(self.dreamer.rejected)
            if cfg.mode == "replay":
                dreams = replay(theme, tasks_by_id)
            else:
                dreams = self.dreamer.dream(theme, cfg.dreams_per_theme, seed=night * 1000 + k)
            report.rejected_dreams += len(self.dreamer.rejected) - rejected_before
            lived = [(d, self._agent(self.store).solve(d, day=night)) for d in dreams]
            trusted = [(d, e) for d, e in lived if any(ok for _, ok in e.pool)]
            for d, e in trusted:
                self.critic_data += [(d.prompt, code, bool(ok)) for code, ok in e.pool]
            report.dreams += len(dreams)
            report.trusted += len(trusted)
            label = theme.id if theme else f"n{night}r{k}"
            report.themes.append({"id": label, "description": theme.description if theme else "random",
                                  "families": theme.families if theme else [],
                                  "dreams": len(dreams), "trusted": len(trusted)})
            trusted_tonight += [d for d, _ in trusted]
            self._consolidate(theme, label, trusted, night, report)

        if cfg.use_protector and report.admitted:
            self._protect(before, night, report)
        self.bank += trusted_tonight
        if cfg.learn_critic:
            self.critic_data += [(e.prompt, code, bool(ok)) for e in today for code, ok in e.pool]
            self.critic_data = self.critic_data[-cfg.critic_window:]
            report.critic_accuracy = self.store.critic.fit(self.critic_data)
        report.seconds = round(time.time() - start, 1)
        return report

    # ---- consolidation -----------------------------------------------------------------------
    def _consolidate(self, theme: Theme | None, label: str, trusted: list, night: int,
                     report: NightReport) -> None:
        cfg = self.config
        if cfg.mode == "replay":
            write = val = trusted
        else:
            write, val = trusted[: (len(trusted) + 1) // 2], trusted[(len(trusted) + 1) // 2:]
        if len(val) < 2:
            report.declined.append({"theme": label, "why": f"only {len(trusted)} checked dreams"})
            return
        description = theme.description if theme else f"using {self.world.subject}"
        failed = [(e.attempts[0].code, e.attempts[0].feedback) for _, e in write if not e.first_passed]
        if theme:
            failed += [(m.attempts[0].code, m.attempts[0].feedback) for m in theme.members if not m.first_passed]
        worked = [next(code for code, ok in e.pool if ok) for _, e in write]
        prompts = [d.prompt for d, _ in trusted] + ([m.prompt for m in theme.members] if theme else [])
        centroid = np.mean([featurize(p) for p in prompts], axis=0)

        proposals: list[Card] = []
        if cfg.learn_strategies and failed and worked:
            text = self._strategy(description, failed, worked)
            if text:
                proposals.append(Card(f"{label}-strategy", label, text, "strategy", centroid, night))
        if cfg.learn_skills and worked:
            code = self._skill(description, worked)
            if code:
                proposals.append(Card(f"{label}-skill", label, code, "skill", centroid, night))
        if not proposals:
            report.declined.append({"theme": label, "why": "nothing proposed"})
            return

        val_tasks = [d for d, _ in val]
        base = self._first_try(self.store, val_tasks)
        best_store, best_score, best_cards = None, base, []
        for cards in [[c] for c in proposals] + ([proposals] if len(proposals) > 1 else []):
            trial = self.store.clone()
            for c in cards:
                trial.add(Card(**{**vars(c), "centroid": c.centroid.copy()}))
            score = self._first_try(trial, val_tasks)
            if score > best_score:
                best_store, best_score, best_cards = trial, score, cards
        gain = best_score - base
        if best_store is not None and gain >= cfg.min_gain:
            for c in best_cards:
                c.gain = gain / len(val_tasks)
                self.store.add(c)
                report.admitted.append({"id": c.id, "kind": c.kind, "theme": label, "text": c.text,
                                        "val_before": base, "val_after": best_score, "val_n": len(val_tasks)})
        else:
            report.declined.append({"theme": label, "why": f"no gain on {len(val_tasks)} held-back dreams "
                                                           f"(base {base}, best {best_score})",
                                    "proposals": [c.text for c in proposals]})

    def _strategy(self, description: str, failed: list, worked: list) -> str:
        prompt = STRATEGY_PROMPT.format(
            theme=description, subject=self.world.subject,
            failed="\n".join(f"{_code_block(c)}\nresult: {f.splitlines()[-1]}" for c, f in failed[:3]),
            worked="\n".join(_code_block(c) for c in worked[:3]))
        try:
            reply = self.llm.generate(prompt, temperature=0.2, max_tokens=200)
        except LLMError:
            return ""
        lines = [ln.strip().lstrip("-*0123456789. ").strip() for ln in reply.splitlines()]
        lines = [ln for ln in lines if len(ln) > 10][:2]
        return " ".join(lines)[:400]

    def _skill(self, description: str, worked: list) -> str:
        prompt = SKILL_PROMPT.format(theme=description, subject=self.world.subject, rules=self.world.skill_rules(),
                                    worked="\n".join(_code_block(c) for c in worked[:3]))
        try:
            code = extract_code(self.llm.generate(prompt, temperature=0.2, max_tokens=500))
        except LLMError:
            return ""
        try:
            tree = ast.parse(code)
        except SyntaxError:
            return ""
        names = [n.name for n in tree.body if isinstance(n, ast.FunctionDef)]
        loose = [n for n in tree.body if not isinstance(n, (ast.FunctionDef, ast.Import, ast.ImportFrom, ast.Expr))]
        existing = {name for c in self.store.active("skill") for name in _function_names(c.text)}
        if not names or loose or set(names) & existing:
            return ""
        return code

    # ---- protection --------------------------------------------------------------------------
    def _protect(self, before: CapabilityStore, night: int, report: NightReport) -> None:
        old = [t for t in self.bank]
        if not old:
            return
        sample = self.rng.sample(old, min(self.config.protect_sample, len(old)))
        was = self._first_try(before, sample)
        now = self._first_try(self.store, sample)
        if now < was:
            for item in report.admitted:
                self.store.retire(item["id"], f"night {night}: old dreams fell from {was} to {now}")
                report.rolled_back.append(item["id"])


def _function_names(code: str) -> list[str]:
    try:
        return [n.name for n in ast.parse(code).body if isinstance(n, ast.FunctionDef)]
    except SyntaxError:
        return []
