"""The one contract every language model must meet to sit inside Circadian.

Circadian never changes a model's weights. It only asks a model for text and, optionally, for
embeddings, so any model that can do those two things can be the agent's cortex, its dreamer or its
grader.
"""

from __future__ import annotations

import json
import re
import urllib.error
import urllib.request
from abc import ABC, abstractmethod

import numpy as np


class LLMError(RuntimeError):
    """A backend failed in a way the caller should see."""


class LLM(ABC):
    """A frozen language model."""

    name: str = "llm"

    @abstractmethod
    def generate(self, prompt: str, *, system: str | None = None, temperature: float = 0.2,
                 max_tokens: int = 800, stop: list[str] | None = None) -> str:
        """Return the model's continuation of ``prompt``."""

    def embed(self, texts: list[str]) -> np.ndarray:
        """Return one row per text. Backends without embeddings raise ``LLMError``."""
        raise LLMError(f"{self.name} has no embedding endpoint; configure a separate embedder")


RETRY_CODES = {429, 500, 502, 503, 504}


def post_json(url: str, payload: dict, headers: dict | None = None, timeout: float = 600.0,
              retries: int = 8) -> dict:
    """POST ``payload`` as JSON and return the decoded reply, raising ``LLMError`` on failure.

    Rate limits and server errors are retried with backoff, honouring ``Retry-After`` when given.
    """
    import time

    data = json.dumps(payload).encode("utf-8")
    request = urllib.request.Request(url, data=data, method="POST",
                                     headers={"Content-Type": "application/json",
                                              "User-Agent": "circadian/0.1", **(headers or {})})
    for attempt in range(retries + 1):
        try:
            with urllib.request.urlopen(request, timeout=timeout) as reply:
                return json.loads(reply.read().decode("utf-8"))
        except urllib.error.HTTPError as err:
            body = err.read().decode("utf-8", "replace")[:500]
            if err.code in RETRY_CODES and attempt < retries:
                wait = err.headers.get("Retry-After")
                try:
                    delay = float(wait) if wait else 2.0 * 2 ** attempt
                except ValueError:
                    delay = 2.0 * 2 ** attempt
                time.sleep(min(delay, 120.0))
                continue
            raise LLMError(f"HTTP {err.code} from {url}: {body}") from err
        except (urllib.error.URLError, TimeoutError) as err:
            if attempt < retries:
                time.sleep(min(2.0 * 2 ** attempt, 60.0))
                continue
            raise LLMError(f"cannot reach {url}: {err}") from err
    raise LLMError(f"gave up on {url}")


def load_env_file(path: str = ".env") -> None:
    """Read KEY=value lines from a local, git-ignored file into the environment (existing values win)."""
    import os
    from pathlib import Path

    file = Path(path)
    if not file.exists():
        return
    for line in file.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


_FENCE = re.compile(r"```(?:python|py)?\s*\n(.*?)```", re.DOTALL)


def extract_code(text: str) -> str:
    """Pull the last fenced Python block out of a model reply, or the reply itself if unfenced."""
    blocks = _FENCE.findall(text)
    if blocks:
        return blocks[-1].strip() + "\n"
    return text.strip() + "\n"


def submission(code: str) -> str:
    """Keep what a submitted solution consists of: imports, functions, classes and constants.

    Small models often append "example usage" that runs at import time; a real submission would not
    include it. Code that does not parse is returned unchanged so its error is reported.
    """
    import ast

    try:
        tree = ast.parse(code)
    except SyntaxError:
        return code
    keep = (ast.Import, ast.ImportFrom, ast.FunctionDef, ast.ClassDef, ast.Assign, ast.AnnAssign)
    body = [node for node in tree.body if isinstance(node, keep)]
    if len(body) == len(tree.body):
        return code
    return ast.unparse(ast.Module(body=body, type_ignores=[])) + "\n"
