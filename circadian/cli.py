"""The ``circadian`` command: give any agent that can run a shell a day/night cycle.

    circadian init --model groq:openai/gpt-oss-20b --library billing=src/billing
    circadian recall "Refund the last 3 invoices of a customer"
    circadian record --task "..." --tried @solution.py --failed --feedback "expected 3, got 4"
    circadian sleep
    circadian status
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from dataclasses import asdict
from pathlib import Path

from .llm.base import load_env_file
from .mind import DEFAULT_HOME, Mind


def find_home(explicit: str | None) -> Path:
    """``--home``, else ``CIRCADIAN_HOME``, else the nearest ``.circadian`` above here, else ``./.circadian``."""
    if explicit:
        return Path(explicit)
    if os.environ.get("CIRCADIAN_HOME"):
        return Path(os.environ["CIRCADIAN_HOME"])
    here = Path.cwd()
    for folder in (here, *here.parents):
        if (folder / DEFAULT_HOME / "config.json").exists():
            return folder / DEFAULT_HOME
    return here / DEFAULT_HOME


def project_path(path: str, home: Path) -> str:
    """A path given relative to here, re-expressed relative to the project that holds the mind."""
    target = Path(path).resolve()
    if not target.exists():
        raise SystemExit(f"circadian: {path} does not exist")
    try:
        return os.path.relpath(target, home.resolve().parent)
    except ValueError:                      # another drive on Windows
        return str(target)


def text_arg(value: str | None) -> str:
    """``@path`` reads a file, ``-`` reads stdin, anything else is the text itself."""
    if value is None:
        return ""
    if value == "-":
        return sys.stdin.read()
    if value.startswith("@") and Path(value[1:]).is_file():
        return Path(value[1:]).read_text(encoding="utf-8")
    return value


def _print(value, as_json: bool) -> None:
    if as_json:
        print(json.dumps(value, indent=1, default=str))
    elif isinstance(value, str):
        print(value)
    else:
        print(json.dumps(value, indent=1, default=str))


def _night_summary(report) -> str:
    lines = [f"night {report.night}: {len(report.themes)} themes, {report.dreams} dreams, {report.trusted} checked"]
    for theme in report.themes:
        lines.append(f"  theme: {theme['description'][:140]}  ({theme['trusted']}/{theme['dreams']} dreams checked)")
    for item in report.admitted:
        lines.append(f"  learned {item['kind']}: {item['text'][:200]}  "
                     f"(first try {item['val_before']} -> {item['val_after']} of {item['val_n']})")
    for item in report.declined:
        lines.append(f"  declined {item['theme']}: {item['why']}")
    for card in report.rolled_back:
        lines.append(f"  rolled back {card}: it made older skills worse")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="circadian", description="Continual learning of capabilities for any agent.")
    ap.add_argument("--home", help="the mind's folder (default: nearest .circadian)")
    sub = ap.add_subparsers(dest="command", required=True)

    p = sub.add_parser("init", help="create a mind in this project")
    p.add_argument("--model", help="model spec sleep rehearses with, e.g. groq:openai/gpt-oss-20b")
    p.add_argument("--dreamer", help="model spec that writes dreams (default: --model)")
    p.add_argument("--library", action="append", default=[], metavar="NAME=PATH",
                   help="a library the agent works with (file or package folder); repeatable")
    p.add_argument("--doc", default="", help="documentation of what the agent works with (text or file path)")
    p.add_argument("--subject", help="how prompts should name what the agent works with")
    p.add_argument("--themes", type=int, default=3)
    p.add_argument("--dreams", type=int, default=6)

    p = sub.add_parser("recall", help="what applies to a task, ready for the prompt")
    p.add_argument("task", help="the task text (or @file, or - for stdin)")
    p.add_argument("--json", action="store_true")

    p = sub.add_parser("record", help="journal one experience")
    p.add_argument("--task", required=True, help="what the agent was asked (text, @file or -)")
    p.add_argument("--tried", default="", help="the final code or action (text, @file or -)")
    p.add_argument("--first-tried", help="the first attempt, if it differed")
    p.add_argument("--feedback", default="", help="what happened: test output, error, user correction")
    outcome = p.add_mutually_exclusive_group(required=True)
    outcome.add_argument("--passed", action="store_true")
    outcome.add_argument("--failed", action="store_true")
    p.add_argument("--attempts", type=int, default=1, help="how many tries it took")
    p.add_argument("--json", action="store_true")

    p = sub.add_parser("imagine", help="rehearse on purpose for work you expect")
    p.add_argument("intent", help="what you expect to face")
    p.add_argument("--n", type=int, default=3)
    p.add_argument("--model")
    p.add_argument("--dreamer")

    p = sub.add_parser("sleep", help="dream on today's experiences and consolidate what helps")
    p.add_argument("--model")
    p.add_argument("--dreamer")
    p.add_argument("--json", action="store_true")

    p = sub.add_parser("status", help="what the mind has learned so far")
    p.add_argument("--json", action="store_true")

    args = ap.parse_args(argv)
    home = find_home(args.home)
    load_env_file(str(home / ".env"))
    load_env_file(".env")

    if args.command == "init":
        library = {}
        for item in args.library:
            name, sep, path = item.partition("=")
            if not sep or not name or not path:
                ap.error(f"--library expects NAME=PATH, got {item!r}")
            library[name.strip()] = project_path(path.strip(), home)
        doc = project_path(args.doc, home) if args.doc and Path(args.doc).is_file() else args.doc
        if (home / "config.json").exists():
            print(f"A mind already exists at {home}; its settings were left unchanged.")
            return 0
        mind = Mind.create(home, model=args.model, dreamer=args.dreamer, library=library, doc=doc,
                           subject=args.subject, themes=args.themes, dreams=args.dreams)
        print(f"Circadian mind ready at {mind.home} (subject: {mind.world.subject})")
        return 0

    try:
        mind = Mind(home)
    except FileNotFoundError as err:
        print(f"{err}. Run `circadian init` first.", file=sys.stderr)
        return 2

    if args.command == "recall":
        found = mind.recall(text_arg(args.task))
        _print(asdict(found) if args.json else (found.text or "(nothing learned applies to this task yet)"),
               args.json)
    elif args.command == "record":
        exp = mind.record(text_arg(args.task), text_arg(args.tried), passed=args.passed,
                          feedback=text_arg(args.feedback), attempts=args.attempts,
                          first_tried=text_arg(args.first_tried) or None)
        _print({"recorded": exp.task_id, "day": exp.day, "first_try": exp.first_passed, "passed": exp.passed},
               args.json)
    elif args.command == "imagine":
        lived = mind.imagine(args.intent, args.n, model=args.model, dreamer=args.dreamer)
        print(f"rehearsed {len(lived)} imagined problems; {sum(e.first_passed for e in lived)} right first try")
    elif args.command == "sleep":
        report = mind.sleep(model=args.model, dreamer=args.dreamer)
        _print(asdict(report) if args.json else _night_summary(report), args.json)
    elif args.command == "status":
        _print(mind.status(), True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
