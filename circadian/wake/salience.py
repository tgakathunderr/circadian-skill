"""Salience: how strongly an experience gripped the agent.

Failure, struggle, surprise (the critic expected one thing and got another) and recurrence (the same
kind of trouble again) all raise it. Sleep dreams about what is salient, not about everything.
"""

from __future__ import annotations

from ..features import cosine, featurize
from ..journal import Experience


def score(exp: Experience, max_rounds: int, earlier_failures: list[Experience]) -> tuple[float, list[str]]:
    total, reasons = 0.0, []
    if not exp.passed:
        total += 1.0
        reasons.append("failed")
    elif not exp.first_passed:
        total += 0.5
        reasons.append("struggled")
    first = exp.attempts[0] if exp.attempts else None
    if first is not None and first.predicted != 0.5:
        surprise = abs(first.predicted - float(first.passed))
        if surprise > 0.5:
            total += surprise - 0.5
            reasons.append(f"surprised ({first.predicted:.2f} vs {int(first.passed)})")
    rounds = max(0, len(exp.attempts) - 1)
    if max_rounds and rounds:
        total += 0.25 * rounds / max_rounds
    if not exp.passed or not exp.first_passed:
        me = featurize(exp.prompt)
        again = sum(cosine(me, featurize(e.prompt)) > 0.5 for e in earlier_failures)
        if again:
            total += min(0.6, 0.2 * again)
            reasons.append(f"recurring x{again}")
    if exp.imagined and total:
        reasons.append("imagined")
    return round(total, 3), reasons


def tag_day(entries: list[Experience], max_rounds: int) -> None:
    """Score every experience of a day in order, in place."""
    failures: list[Experience] = []
    for exp in entries:
        exp.salience, exp.reasons = score(exp, max_rounds, failures)
        if not exp.first_passed:
            failures.append(exp)
