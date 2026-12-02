"""The circadian cycle: wake (act, experience, imagine), then sleep, day after day."""

from __future__ import annotations

import random
from dataclasses import dataclass, field

from .journal import Experience, Journal
from .llm import LLM
from .sleep.dreamer import Dreamer
from .sleep.night import NightReport, Sleep, SleepConfig
from .store import CapabilityStore
from .wake import salience
from .wake.agent import AgentConfig, WakeAgent
from .worlds import Task, World


@dataclass
class DayReport:
    day: int
    tasks: int
    first_try: float
    solved: float
    imagined: int = 0
    by_family: dict = field(default_factory=dict)


def rates(entries: list[Experience]) -> tuple[float, float, dict]:
    if not entries:
        return 0.0, 0.0, {}
    fams: dict[str, list] = {}
    for e in entries:
        fams.setdefault(e.family, []).append(e.first_passed)
    return (sum(e.first_passed for e in entries) / len(entries), sum(e.passed for e in entries) / len(entries),
            {f: round(sum(v) / len(v), 3) for f, v in sorted(fams.items())})


class Life:
    """One agent living through days and nights in one world."""

    def __init__(self, llm: LLM, world: World, agent_config: AgentConfig | None = None,
                 sleep_config: SleepConfig | None = None, store: CapabilityStore | None = None,
                 dreamer_llm: LLM | None = None, memory=None, imagination: int = 0, seed: int = 0,
                 families: list[str] | None = None):
        self.llm = llm
        self.world = world
        self.agent_config = agent_config or AgentConfig()
        self.store = store or CapabilityStore()
        self.journal = Journal()
        self.memory = memory                     # an episodic baseline's memory, if any
        self.imagination = imagination           # rehearsals per evening; 0 turns imagination off
        self.seed = seed
        self.families = families
        self.sleep = Sleep(llm, world, self.store, self.agent_config, sleep_config, dreamer_llm, seed)
        self.dreamer = Dreamer(dreamer_llm or llm, world)
        self.tasks_by_id: dict[str, Task] = {}
        self.days: list[DayReport] = []
        self.nights: list[NightReport] = []

    def agent(self, memory_on: bool = True) -> WakeAgent:
        recall = self.memory.recall if (self.memory is not None and memory_on) else None
        return WakeAgent(self.llm, self.world, self.store, self.agent_config, recall=recall)

    def todays_tasks(self, day: int, n: int) -> list[Task]:
        return self.world.tasks("train", n, seed=self.seed * 10_000 + day, families=self.families)

    def wake(self, day: int, n: int) -> DayReport:
        agent = self.agent()
        entries = []
        for task in self.todays_tasks(day, n):
            self.tasks_by_id[task.id] = task
            exp = agent.solve(task, day=day)
            entries.append(exp)
            if self.memory is not None:
                self.memory.learn(exp)
        imagined = []
        if self.imagination:
            preview = [t.prompt for t in self.todays_tasks(day + 1, n)[:3]]
            intent = "upcoming work like: " + " | ".join(preview)
            for task in self.dreamer.dream(None, self.imagination, seed=day, intent=intent):
                self.tasks_by_id[task.id] = task
                imagined.append(agent.solve(task, day=day, imagined=True))
        self._credit(entries)
        salience.tag_day(entries + imagined, self.agent_config.rounds)
        for e in entries + imagined:
            self.journal.add(e)
        first, solved, fams = rates(entries)
        report = DayReport(day, len(entries), round(first, 3), round(solved, 3), len(imagined), fams)
        self.days.append(report)
        return report

    def _credit(self, entries: list[Experience]) -> None:
        """The router learns: a card that helped on a real task pulls its centroid toward that task."""
        cards = {c.id: c for c in self.store.cards}
        for exp in entries:
            for card_id in exp.cards_used:
                card = cards.get(card_id)
                if card is None:
                    continue
                card.uses += 1
                if exp.first_passed:
                    card.helped += 1
                    card.absorb(exp.prompt)

    def sleep_night(self, day: int) -> NightReport:
        report = self.sleep.night(self.journal.day(day), self.tasks_by_id, day)
        self.nights.append(report)
        return report

    def live(self, days: int, tasks_per_day: int, log=None) -> None:
        for day in range(days):
            d = self.wake(day, tasks_per_day)
            n = self.sleep_night(day)
            if log:
                log(d, n)

    def evaluate(self, split: str, n: int, seed: int, memory_on: bool = False,
                 families: list[str] | None = None) -> dict:
        """Score on unseen tasks. With ``memory_on=False`` no episodic memory is consulted."""
        agent = self.agent(memory_on=memory_on)
        tasks = self.world.tasks(split, n, seed=seed, families=families)
        entries = [agent.solve(t) for t in tasks]
        first, solved, fams = rates(entries)
        return {"split": split, "n": len(entries), "first_try": round(first, 3), "solved": round(solved, 3),
                "by_family": fams, "memory_on": memory_on}


def shuffled(items: list, seed: int) -> list:
    out = list(items)
    random.Random(seed).shuffle(out)
    return out
