"""Thematic Dreaming: new situations on the same theme.

The dreamer keeps the theme of what gripped the agent and changes everything else: subject matter,
names, fields, details and difficulty. Each dream states its answer in plain Python over the raw data,
so the truth never depends on what the agent believes about the library.

Two control modes exist for experiments: ``replay`` dreams the exact tasks again, and ``random``
dreams arbitrary problems unrelated to what happened.
"""

from __future__ import annotations

import re

from ..features import cosine, featurize
from ..llm import LLM, LLMError
from ..worlds import Task, World
from .themes import Theme

DREAM_PROMPT = """You are dreaming: inventing new practice problems for a programmer.
{focus}
{reference}
{raw_kinds}
Write {n} NEW problem(s). {variation}
Write each problem as one ```python block that defines exactly these four things:
PROMPT (what to compute, naming each argument in backticks with its qk type), KINDS (the input kind
of each argument of solve, in order), make_case(rng) (returns a dict from each argument to raw JSON
data, varied so different cases have different answers) and reference(...) (the correct answer,
computed from the raw data in plain Python, without qk).

This example only shows the format; your problem must be about the situation described above.
```python
PROMPT = "`registry` is a qk.Registry mapping tool names to their weight in grams, and `names` a list of tool names. Return the names whose weight is above `limit`, in order, ignoring unknown names."
KINDS = {{"registry": "Registry", "names": "raw", "limit": "raw"}}
def make_case(rng):
    tools = ["saw", "drill", "file", "plane", "rasp", "awl"]
    registry = {{t: rng.randint(50, 900) for t in tools if rng.random() < 0.7}}
    return {{"registry": registry, "names": rng.sample(tools, 4), "limit": rng.randint(100, 600)}}
def reference(registry, names, limit):
    return [n for n in names if n in registry and registry[n] > limit]
```"""

THEMATIC = ("Keep the same underlying difficulty, but put it in a different situation: other subject "
            "matter, names, fields and details. Make some easier and some harder than what happened.")
RANDOM = "Make them about any use of qk at all; vary the subject matter."

_BLOCK = re.compile(r"```(?:python|py)?\s*\n(.*?)```", re.DOTALL)
_PROMPT_LINE = re.compile(r"^PROMPT\s*=", re.MULTILINE)


def split_problems(reply: str) -> list[str]:
    """Join every code block, then cut at each top-level ``PROMPT =``: small models often spread one
    problem over several blocks, or put several problems in one."""
    code = "\n".join(_BLOCK.findall(reply)) or reply
    starts = [m.start() for m in _PROMPT_LINE.finditer(code)]
    if not starts:
        return []
    header = code[: starts[0]]                      # imports written before the first problem
    ends = starts[1:] + [len(code)]
    return [header + code[s:e] for s, e in zip(starts, ends)]


def focus_text(theme: Theme) -> str:
    lines = [f"The programmer struggled with this theme: {theme.description}", "What happened:"]
    for exp in theme.members[:3]:
        last = exp.attempts[-1]
        lines.append(f"- Task: {exp.prompt}\n  {exp.kinds}\n  Their result: {last.feedback.splitlines()[-1]}")
    return "\n".join(lines)


class Dreamer:
    def __init__(self, llm: LLM, world: World, per_call: int = 1, temperature: float = 0.9):
        self.llm = llm
        self.world = world
        self.per_call = per_call
        self.temperature = temperature
        self.rejected: list[str] = []

    def _compile_all(self, reply: str, prefix: str, seed: int, meta: dict, avoid: list) -> list[Task]:
        tasks = []
        for j, source in enumerate(split_problems(reply)):
            task = self.world.compile_dream(source, f"{prefix}-{j}", seed + j, meta)
            if isinstance(task, str):
                self.rejected.append(task)
                continue
            vec = featurize(task.prompt)
            if any(cosine(vec, other) > 0.97 for other in avoid):
                self.rejected.append("too close to something already dreamed or lived")
                continue
            avoid.append(vec)
            tasks.append(task)
        return tasks

    def dream(self, theme: Theme | None, n: int, seed: int, intent: str | None = None,
              max_calls: int | None = None) -> list[Task]:
        """``theme`` for Thematic Dreaming, ``intent`` for imagination, neither for random dreams."""
        if theme is not None:
            focus, variation, tag = focus_text(theme), THEMATIC, theme.id
            avoid = [featurize(m.prompt) for m in theme.members]
        elif intent is not None:
            focus, variation, tag, avoid = f"The programmer expects to face this: {intent}", THEMATIC, "imagined", []
        else:
            focus, variation, tag, avoid = "", RANDOM, "random", []
        prompt = DREAM_PROMPT.format(focus=focus, reference=self.world.reference(),
                                     raw_kinds=self.world.raw_kinds(), n=self.per_call, variation=variation)
        dreams: list[Task] = []
        calls = max_calls or max(2, 2 * n // self.per_call + 1)
        for call in range(calls):
            if len(dreams) >= n:
                break
            try:
                reply = self.llm.generate(prompt, temperature=self.temperature, max_tokens=1600)
            except LLMError as err:
                self.rejected.append(str(err))
                continue
            dreams += self._compile_all(reply, f"dream-{tag}-{seed}-{call}", seed * 100 + call * 10,
                                        {"theme": tag}, avoid)
        return dreams[:n]


def replay(theme: Theme, tasks_by_id: dict[str, Task]) -> list[Task]:
    """Control: the exact tasks that gripped the agent, lived again unchanged."""
    return [tasks_by_id[m.task_id] for m in theme.members if m.task_id in tasks_by_id]
