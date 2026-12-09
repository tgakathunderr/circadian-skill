"""Theme extraction: from what gripped the agent to the skill underneath it.

Salient experiences are grouped by similarity, and the frozen LLM names what each group has in
common as a general skill or difficulty, never as the specific event.
"""

from __future__ import annotations

import random
from dataclasses import dataclass, field

from ..features import cosine, featurize
from ..journal import Experience
from ..llm import LLM, LLMError


@dataclass
class Theme:
    id: str
    description: str
    members: list[Experience]
    night: int
    families: list[str] = field(default_factory=list)   # ground truth of members, for analysis only


THEME_PROMPT = """Below are programming tasks you found hard today, what you wrote, and what happened.

{cases}

In one or two sentences, name the general skill or difficulty these share: the kind of problem, not the
particular names or data. Say which {subject} features are involved. Reply with the description only."""


def _signal(exp: Experience) -> str:
    last = exp.attempts[-1] if exp.attempts else None
    return exp.prompt + "\n" + (last.code if last else "") + "\n" + (last.feedback if last else "")


def select(entries: list[Experience], limit: int, use_salience: bool, rng: random.Random,
           threshold: float = 0.5) -> list[Experience]:
    if not use_salience:
        pool = list(entries)
        rng.shuffle(pool)
        return pool[:limit]
    gripping = [e for e in entries if e.salience >= threshold]
    return sorted(gripping, key=lambda e: -e.salience)[:limit]


def group(entries: list[Experience], max_groups: int, threshold: float = 0.45) -> list[list[Experience]]:
    """Greedy grouping by similarity of task, code and feedback."""
    groups: list[tuple] = []
    for exp in entries:
        vec = featurize(_signal(exp))
        best = max(groups, key=lambda g: cosine(vec, g[0]), default=None)
        if best is not None and cosine(vec, best[0]) >= threshold:
            best[1].append(exp)
            n = len(best[1])
            groups[groups.index(best)] = ((best[0] * (n - 1) + vec) / n, best[1])
        else:
            groups.append((vec, [exp]))
    groups.sort(key=lambda g: -sum(e.salience for e in g[1]))
    return [g[1] for g in groups[:max_groups]]


def describe(llm: LLM, members: list[Experience], subject: str = "Python") -> str:
    cases = []
    for exp in members[:3]:
        last = exp.attempts[-1]
        cases.append(f"Task: {exp.prompt}\n{exp.kinds}\nYou wrote:\n{last.code.strip()}\nResult:\n{last.feedback}")
    try:
        text = llm.generate(THEME_PROMPT.format(cases="\n\n".join(cases), subject=subject), temperature=0.2, max_tokens=150)
    except LLMError:
        text = ""
    text = " ".join(text.split())
    return text or members[0].prompt


def extract(llm: LLM, entries: list[Experience], night: int, max_themes: int, use_salience: bool,
            rng: random.Random, subject: str = "Python") -> list[Theme]:
    chosen = select(entries, limit=4 * max_themes, use_salience=use_salience, rng=rng)
    themes = []
    for i, members in enumerate(group(chosen, max_themes)):
        themes.append(Theme(id=f"n{night}t{i}", description=describe(llm, members, subject), members=members,
                            night=night, families=[m.family for m in members]))
    return themes
