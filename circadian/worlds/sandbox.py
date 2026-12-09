"""Runs untrusted model-written code in a separate Python process with a time limit."""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class RunResult:
    returncode: int
    stdout: str
    stderr: str
    timed_out: bool
    files: dict[str, str]


def _bare_env() -> dict[str, str]:
    """Only what Python needs to start: model-written code never sees API keys or other secrets."""
    keep = ("PATH", "SYSTEMROOT", "SystemRoot", "TEMP", "TMP", "WINDIR")
    return {k: v for k, v in os.environ.items() if k in keep}


def run_python(main: str, files: dict[str, str], timeout: float = 10.0,
               read_back: tuple[str, ...] = ()) -> RunResult:
    """Write ``files`` and ``main.py`` into a fresh folder, run ``main.py`` isolated, return output.

    ``read_back`` names files the script writes that the caller wants returned.
    """
    with tempfile.TemporaryDirectory(prefix="circadian_") as tmp:
        folder = Path(tmp)
        for name, text in files.items():
            target = folder / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(text, encoding="utf-8")
        (folder / "main.py").write_text(main, encoding="utf-8")
        try:
            proc = subprocess.run([sys.executable, "-I", "main.py"], cwd=folder, capture_output=True,
                                  text=True, timeout=timeout, env=_bare_env())
            code, out, err, timed_out = proc.returncode, proc.stdout, proc.stderr, False
        except subprocess.TimeoutExpired as exc:
            code, timed_out = -1, True
            out = exc.stdout.decode() if isinstance(exc.stdout, bytes) else (exc.stdout or "")
            err = "timed out"
        back = {name: (folder / name).read_text(encoding="utf-8")
                for name in read_back if (folder / name).exists()}
        return RunResult(code, out[-4000:], err[-4000:], timed_out, back)
