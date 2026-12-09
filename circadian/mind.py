"""Mind: Circadian for any agent.

An agent of any kind (a coding assistant, a tool-calling bot, a LangChain or OpenAI-Agents loop, a
plain script) keeps a Mind in a folder. Three calls connect it:

* ``recall(task)`` before working: the lessons and verified helpers that apply, ready for the prompt.
* ``record(task, tried, passed, feedback)`` after working: one experience, into the journal.
* ``sleep()`` at the end of a day or session: themes, dreams, checking, consolidation.

The agent's own model never has to change. Sleep uses any model spec (``groq:...``, ``anthropic:...``,
``ollama:...``); what it admits is kept only if it measurably helps on checked dreams.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass, field
from pathlib import Path

from .journal import Attempt, Experience, Journal
from .llm import LLM, make_llm
from .sleep.dreamer import Dreamer
from .sleep.night import NightReport, Sleep, SleepConfig
from .store import CapabilityStore
from .wake import salience
from .wake.agent import AgentConfig, WakeAgent
from .worlds import PythonWorld, Task
from .worlds.python_world import read_sources

DEFAULT_HOME = ".circadian"
UNRECORDED = "# (this attempt was not recorded)"


@dataclass
class Settings:
    model: str | None = None          # the model sleep rehearses with; ideally the agent's own
    dreamer: str | None = None        # a model to write dreams; defaults to ``model``
    doc: str = ""                     # what the agent works with: text, or a path to a file
    library: dict = field(default_factory=dict)   # import name -> file or package folder
    subject: str | None = None        # how prompts name it; defaults to the library names
    themes: int = 3
    dreams: int = 6
    candidates: int = 2
    rounds: int = 1
    day: int = 0


@dataclass
class Recall:
    text: str                         # paste into the agent's prompt; empty when nothing applies
    strategies: list[str]
    skills: list[str]                 # one API line per helper
    skills_path: str                  # the module the helpers live in
    card_ids: list[str]


def _key(task: str) -> str:
    return hashlib.sha1(" ".join(task.split()).encode("utf-8")).hexdigest()[:16]


def _task_row(task: Task) -> dict:
    return {**asdict(task), "cases": list(task.cases), "expected": list(task.expected)}


def _task_from(row: dict) -> Task:
    return Task(**{**row, "cases": tuple(row["cases"]), "expected": tuple(row["expected"])})


class Mind:
    """A persistent Circadian mind kept in one folder."""

    def __init__(self, home: str | Path = DEFAULT_HOME):
        self.home = Path(home)
        if not (self.home / "config.json").exists():
            raise FileNotFoundError(f"no Circadian mind at {self.home}; create one with Mind.create()")
        self.settings = Settings(**json.loads((self.home / "config.json").read_text(encoding="utf-8")))
        store_dir = self.home / "store"
        self.store = CapabilityStore.load(store_dir) if (store_dir / "cards.json").exists() else CapabilityStore()
        self._world: PythonWorld | None = None

    @classmethod
    def create(cls, home: str | Path = DEFAULT_HOME, exist_ok: bool = True, **settings) -> "Mind":
        """Make a mind. ``library`` and ``doc`` paths are relative to the folder that holds ``home``."""
        home = Path(home)
        if (home / "config.json").exists():
            if not exist_ok:
                raise FileExistsError(f"a Circadian mind already exists at {home}")
            return cls(home)
        home.mkdir(parents=True, exist_ok=True)
        (home / "config.json").write_text(json.dumps(asdict(Settings(**settings)), indent=1), encoding="utf-8")
        (home / ".gitignore").write_text(".env\n", encoding="utf-8")
        return cls(home)

    # ---- the world the agent works in --------------------------------------------------------
    @property
    def world(self) -> PythonWorld:
        if self._world is None:
            base = self.home.resolve().parent
            doc = self.settings.doc
            if doc and len(doc) < 260 and (base / doc).is_file():
                doc = (base / doc).read_text(encoding="utf-8")
            library = {name: str(base / path) for name, path in self.settings.library.items()}
            self._world = PythonWorld(doc, read_sources(library), self.settings.subject)
        return self._world

    # ---- before a task -----------------------------------------------------------------------
    def recall(self, task: str) -> Recall:
        cards = self.store.for_task(task)
        strategies = [c.text for c in cards if c.kind == "strategy"]
        skills = [line for c in cards if c.kind == "skill" for line in c.skill_api().splitlines()]
        path = self._write_skills()
        parts = []
        if strategies:
            parts.append("Lessons you have learned (each verified to help):\n" + "\n".join(f"- {s}" for s in strategies))
        if skills:
            parts.append(f"Verified helpers you can import (`import skills`, module at {path}):\n" + "\n".join(skills))
        pending = self._read_json("recalls.json", {})
        pending.pop(_key(task), None)
        pending[_key(task)] = [c.id for c in cards]
        self._write_json("recalls.json", dict(list(pending.items())[-200:]))
        return Recall("\n\n".join(parts), strategies, skills, str(path), [c.id for c in cards])

    # ---- after a task ------------------------------------------------------------------------
    def record(self, task: str, tried: str, passed: bool, feedback: str = "", attempts: int = 1,
               first_passed: bool | None = None, first_tried: str | None = None, signature: str = "",
               imagined: bool = False) -> Experience:
        """Journal one experience. ``tried`` is the final code or action, ``feedback`` what happened."""
        if not task.strip():
            raise ValueError("task must describe what the agent was asked to do")
        if first_passed is None:
            first_passed = passed and attempts <= 1
        predicted = self.store.score(task, tried)
        if first_passed:
            steps = [Attempt(tried, predicted, True, True, feedback or "passed")]
        else:
            n = max(int(attempts), 2 if passed else 1)
            failed_code = first_tried or (tried if not passed else UNRECORDED)
            first = Attempt(failed_code, predicted, False, False, feedback or "failed")
            middle = [Attempt(UNRECORDED, 0.5, False, False, "failed") for _ in range(n - 2)]
            last = Attempt(tried, 0.5, passed, passed, "passed" if passed else (feedback or "failed"))
            steps = [first, *middle, last] if n > 1 else [first]
        pending = self._read_json("recalls.json", {})
        used = pending.pop(_key(task), [])                 # credit a recall once, for this attempt only
        if used:
            self._write_json("recalls.json", pending)
        exp = Experience(task_id=f"host-{self.settings.day}-{_key(task)}", family="host", prompt=task.strip(),
                         kinds=signature, example="", attempts=steps, imagined=imagined, day=self.settings.day,
                         cards_used=used, pool=[[tried, bool(passed)]] + ([[first_tried, False]] if first_tried else []))
        self._credit(exp)
        with (self.home / "journal.jsonl").open("a", encoding="utf-8") as f:
            f.write(json.dumps(asdict(exp)) + "\n")
        return exp

    def _credit(self, exp: Experience) -> None:
        cards = {c.id: c for c in self.store.cards}
        for card_id in exp.cards_used:
            card = cards.get(card_id)
            if card is None:
                continue
            card.uses += 1
            if exp.first_passed:
                card.helped += 1
                card.absorb(exp.prompt)
        if exp.cards_used:
            self.store.save(self.home / "store")

    # ---- the evening and the night -----------------------------------------------------------
    def _llms(self, llm: LLM | None, dreamer_llm: LLM | None, model: str | None,
              dreamer: str | None) -> tuple[LLM, LLM]:
        spec = model or self.settings.model
        if llm is None:
            if not spec:
                raise ValueError("sleep needs a model: pass one, or set `model` when creating the mind")
            llm = make_llm(spec)
        dspec = dreamer or self.settings.dreamer
        return llm, dreamer_llm or (make_llm(dspec) if dspec else llm)

    def _agent_config(self) -> AgentConfig:
        return AgentConfig(candidates=self.settings.candidates, rounds=self.settings.rounds)

    def imagine(self, intent: str, n: int = 3, llm: LLM | None = None, dreamer_llm: LLM | None = None,
                model: str | None = None, dreamer: str | None = None) -> list[Experience]:
        """Rehearse on purpose: problems like ``intent``, lived now, journalled as imagined."""
        llm, dreamer_llm = self._llms(llm, dreamer_llm, model, dreamer)
        tasks = Dreamer(dreamer_llm, self.world).dream(None, n, seed=self.settings.day, intent=intent)
        agent = WakeAgent(llm, self.world, self.store, self._agent_config())
        lived = [agent.solve(t, day=self.settings.day, imagined=True) for t in tasks]
        with (self.home / "journal.jsonl").open("a", encoding="utf-8") as f:
            for exp in lived:
                f.write(json.dumps(asdict(exp)) + "\n")
        return lived

    def sleep(self, llm: LLM | None = None, dreamer_llm: LLM | None = None, model: str | None = None,
              dreamer: str | None = None, config: SleepConfig | None = None) -> NightReport:
        """One night over everything journalled since the last sleep. Starts a new day afterwards."""
        day = self.settings.day
        journal = Journal.load(self.home / "journal.jsonl")
        today = journal.day(day)
        if not today:
            report = NightReport(day)
        else:
            llm, dreamer_llm = self._llms(llm, dreamer_llm, model, dreamer)
            salience.tag_day(today, max(1, self.settings.rounds))
            cfg = config or SleepConfig(max_themes=self.settings.themes, dreams_per_theme=self.settings.dreams)
            night = Sleep(llm, self.world, self.store, self._agent_config(), cfg, dreamer_llm, seed=day)
            night.bank = [_task_from(r) for r in self._read_lines("bank.jsonl")]
            night.critic_data = [tuple(r) for r in self._read_lines("critic.jsonl")]
            report = night.night(today, {}, day)
            self.store.save(self.home / "store")
            self._write_lines("bank.jsonl", [_task_row(t) for t in night.bank])
            self._write_lines("critic.jsonl", [list(r) for r in night.critic_data])
            journal.save(self.home / "journal.jsonl")          # keeps the salience just computed
        with (self.home / "nights.jsonl").open("a", encoding="utf-8") as f:
            f.write(json.dumps(asdict(report)) + "\n")
        self.settings.day = day + 1
        (self.home / "config.json").write_text(json.dumps(asdict(self.settings), indent=1), encoding="utf-8")
        self._write_skills()
        return report

    # ---- looking at it -----------------------------------------------------------------------
    def status(self) -> dict:
        journal = Journal.load(self.home / "journal.jsonl")
        today = journal.day(self.settings.day)
        return {"home": str(self.home), "day": self.settings.day, "model": self.settings.model,
                "subject": self.world.subject, "today": {"experiences": len(today),
                                                        "failed": sum(not e.passed for e in today),
                                                        "imagined": sum(e.imagined for e in today)},
                "store": self.store.summary(),
                "cards": [{"id": c.id, "kind": c.kind, "active": c.active, "uses": c.uses, "helped": c.helped,
                           "text": c.text if c.kind == "strategy" else c.skill_api()} for c in self.store.cards]}

    # ---- files -------------------------------------------------------------------------------
    def _write_skills(self) -> Path:
        path = self.home / "skills.py"
        path.write_text(self.store.files(self.world.skill_header())["skills.py"] or "# no skills yet\n",
                        encoding="utf-8")
        return path

    def _read_json(self, name: str, default):
        path = self.home / name
        return json.loads(path.read_text(encoding="utf-8")) if path.exists() else default

    def _write_json(self, name: str, value) -> None:
        (self.home / name).write_text(json.dumps(value), encoding="utf-8")

    def _read_lines(self, name: str) -> list:
        path = self.home / name
        if not path.exists():
            return []
        return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]

    def _write_lines(self, name: str, rows: list) -> None:
        (self.home / name).write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")


__all__ = ["Mind", "Recall", "Settings"]
